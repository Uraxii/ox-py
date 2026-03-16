"""Organization module."""

from __future__ import annotations

from typing import Any

from ._base import _BaseModule, _strip_none


class OrganizationModule(_BaseModule):
    """Manage organization members and invitations.

    Attach to a client as ``client.organization``.
    """

    def get_members(self) -> dict[str, Any]:
        """Retrieve all organization members.

        Returns:
            List of ``member`` objects with ``id``, ``name``, ``email``,
            ``role``, ``scopes``.
        """
        query = """
        query GetMembers {
          getMembers {
            id
            name
            email
            role
            scopes
            createdAt
            lastLogin
          }
        }
        """
        return self._execute(query)

    def get_global_roles(self) -> dict[str, Any]:
        """Retrieve available global roles.

        Returns:
            List of ``role`` objects with ``id``, ``name``, ``displayName``,
            ``permissions``.
        """
        query = """
        query GetGlobalRoles {
          getGlobalRoles {
            id
            name
            displayName
            permissions
          }
        }
        """
        return self._execute(query)

    def get_invitations(self) -> dict[str, Any]:
        """Retrieve all pending invitations.

        Returns:
            List of ``invitation`` objects.
        """
        query = """
        query GetInvitations {
          getInvitations {
            id
            email
            role
            scopes
            status
            createdAt
            expiresAt
            invitedBy
          }
        }
        """
        return self._execute(query)

    def create_invitation(
        self,
        email: str,
        role: str,
        *,
        scopes: list[str] | None = None,
    ) -> dict[str, Any]:
        """Create a single organization invitation.

        Args:
            email: Recipient email address.
            role: Role to assign (role ID or name).
            scopes: Optional list of scope restrictions.

        Returns:
            ``createInvitation`` response (``invitation`` object).
        """
        mutation = """
        mutation CreateInvitation($input: invitationInput!) {
          createInvitation(input: $input) {
            id
            email
            role
            status
            createdAt
            expiresAt
          }
        }
        """
        return self._execute(
            mutation,
            {
                "input": _strip_none(
                    {"email": email, "role": role, "scopes": scopes}
                )
            },
        )

    def create_multiple_invitations(
        self,
        invitations: list[dict],
    ) -> dict[str, Any]:
        """Create multiple organization invitations in one call.

        Args:
            invitations: List of invitation dicts, each with ``email``,
                ``role``, and optional ``scopes``.

        Returns:
            ``createMultipleInvitations`` response.
        """
        mutation = """
        mutation CreateMultipleInvitations($input: [invitationInput!]!) {
          createMultipleInvitations(input: $input) {
            id
            email
            role
            status
            createdAt
          }
        }
        """
        return self._execute(mutation, {"input": invitations})

    def delete_invitation(self, invitation_id: str) -> dict[str, Any]:
        """Delete a pending invitation.

        Args:
            invitation_id: Invitation identifier.

        Returns:
            Mutation response.
        """
        mutation = """
        mutation DeleteInvitation($id: String!) {
          deleteInvitation(id: $id) {
            success
          }
        }
        """
        return self._execute(mutation, {"id": invitation_id})

    def resend_invitation(self, invitation_id: str) -> dict[str, Any]:
        """Resend an existing invitation email.

        Args:
            invitation_id: Invitation identifier.

        Returns:
            Mutation response.
        """
        mutation = """
        mutation ResendInvitation($id: String!) {
          resendInvitation(id: $id) {
            success
          }
        }
        """
        return self._execute(mutation, {"id": invitation_id})

    def update_member(
        self,
        member_id: str,
        *,
        role: str | None = None,
        scopes: list[str] | None = None,
    ) -> dict[str, Any]:
        """Update an organization member's role or scopes.

        Args:
            member_id: Member identifier.
            role: New role assignment.
            scopes: New scope restrictions.

        Returns:
            ``updateMember`` response (``updateMemberResponse``).
        """
        mutation = """
        mutation UpdateMember($input: updateMemberInput!) {
          updateMember(input: $input) {
            id
            email
            role
            scopes
          }
        }
        """
        return self._execute(
            mutation,
            {
                "input": _strip_none(
                    {"memberId": member_id, "role": role, "scopes": scopes}
                )
            },
        )

    def delete_member(self, member_id: str) -> dict[str, Any]:
        """Remove a member from the organization.

        Args:
            member_id: Member identifier.

        Returns:
            Mutation response.
        """
        mutation = """
        mutation DeleteMember($id: String!) {
          deleteMember(id: $id) {
            success
          }
        }
        """
        return self._execute(mutation, {"id": member_id})
