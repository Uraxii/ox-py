"""Tags module."""

from __future__ import annotations

from typing import Any

from ._base import _BaseModule, _strip_none


class TagsModule(_BaseModule):
    """Manage organizational tags and hierarchies.

    Attach to a client as ``client.tags``.
    """

    def get_all_tags(
        self,
        *,
        search: str | None = None,
        tag_type: str | None = None,
        limit: int | None = None,
        offset: int | None = None,
    ) -> dict[str, Any]:
        """Retrieve all available tags.

        Args:
            search: Optional search term to filter tags by name.
            tag_type: Optional ``OxTagType`` enum value to filter by type.
            limit: Max results to return.
            offset: Pagination offset.

        Returns:
            ``getAllTags`` response (``getAllTagsResponse``).
        """
        query = """
        query GetAllTags($input: getTagsInput!) {
          getAllTags(input: $input) {
            total
            tags {
              id
              name
              type
              description
              parentId
              createdAt
              updatedAt
            }
          }
        }
        """
        variables = {
            "input": _strip_none(
                {
                    "search": search,
                    "tagType": tag_type,
                    "limit": limit,
                    "offset": offset,
                }
            )
        }
        return self._execute(query, variables)

    def get_app_tags(
        self,
        app_ids: list[str],
        *,
        filters: dict | None = None,
    ) -> dict[str, Any]:
        """Retrieve tags associated with specific applications.

        Args:
            app_ids: List of application IDs.
            filters: Optional ``getAppsTagsInputFilter`` object.

        Returns:
            ``getAppTags`` response (``getAppsTagsRes``).
        """
        query = """
        query GetAppTags($input: getAppsTagsInput!) {
          getAppTags(input: $input) {
            appId
            tags {
              id
              name
              type
              description
            }
          }
        }
        """
        return self._execute(
            query,
            {"input": _strip_none({"appIds": app_ids, "filters": filters})},
        )

    def add_tags(self, tags: list[dict]) -> dict[str, Any]:
        """Create new tags.

        Args:
            tags: List of tag dicts. Each tag should include at minimum
                ``name`` and ``type`` (``OxTagType`` enum).
                Optional fields: ``description``, ``parentId``.

        Returns:
            ``addTags`` response (``addTagRes``).
        """
        mutation = """
        mutation AddTags($input: addTagInput!) {
          addTags(input: $input) {
            created {
              id
              name
              type
              description
            }
          }
        }
        """
        return self._execute(mutation, {"input": {"tags": tags}})

    def modify_apps_tags(
        self,
        app_ids: list[str],
        tag_ids_to_add: list[str] | None = None,
        tag_ids_to_remove: list[str] | None = None,
    ) -> dict[str, Any]:
        """Add or remove tags from applications.

        Args:
            app_ids: Application IDs to update.
            tag_ids_to_add: Tag IDs to associate with the applications.
            tag_ids_to_remove: Tag IDs to disassociate.

        Returns:
            Mutation response.
        """
        mutation = """
        mutation ModifyAppsTags($input: modifyAppsTagsInput!) {
          modifyAppsTags(input: $input) {
            success
          }
        }
        """
        return self._execute(
            mutation,
            {
                "input": _strip_none(
                    {
                        "appIds": app_ids,
                        "tagIdsToAdd": tag_ids_to_add,
                        "tagIdsToRemove": tag_ids_to_remove,
                    }
                )
            },
        )

    def remove_tags(self, tag_ids: list[str]) -> dict[str, Any]:
        """Delete tags by ID.

        Args:
            tag_ids: IDs of tags to delete.

        Returns:
            Mutation response.
        """
        mutation = """
        mutation RemoveTags($input: deleteTagsInput!) {
          removeTags(input: $input) {
            success
            deletedIds
          }
        }
        """
        return self._execute(mutation, {"input": {"tagIds": tag_ids}})

    def update_org_unit_hierarchy(
        self,
        hierarchy: list[dict],
    ) -> dict[str, Any]:
        """Update the organizational unit tag hierarchy structure.

        Args:
            hierarchy: List of ``orgUnitHierarchyItemInput`` dicts, each with
                ``id``, ``parentId``, and ``order`` fields.

        Returns:
            Mutation response.
        """
        mutation = """
        mutation UpdateOrgUnitHierarchy($input: orgUnitHierarchyInput!) {
          updateOrgUnitHierarchy(input: $input) {
            success
          }
        }
        """
        return self._execute(mutation, {"input": {"hierarchy": hierarchy}})
