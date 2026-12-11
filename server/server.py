"""
Copyright 2025 Perforce Software, Inc.

Licensed under the Apache License, Version 2.0 (the "License");
you may not use this file except in compliance with the License.
You may obtain a copy of the License at

    http://www.apache.org/licenses/LICENSE-2.0

Unless required by applicable law or agreed to in writing, software
distributed under the License is distributed on an "AS IS" BASIS,
WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
See the License for the specific language governing permissions and
limitations under the License.

Modified from bzm-mcp tools/skills_manager.py: standalone FastMCP server
without BlazeMeter runtime, task storage or telemetry.
"""
import asyncio
import traceback
from typing import Any, Dict, List, Optional

from mcp.server.fastmcp import FastMCP
from pydantic import BaseModel, Field

from skills import (
    TOOLS_PREFIX,
    is_skill_uri,
    list_skill_resources_uri,
    list_skills,
    parse_skill_uri,
    read_skill_definition,
    read_skill_file,
)

# This it's based on the ideas behind Anthropic Skills
# More info about Skills https://github.com/anthropics/skills


class BaseResult(BaseModel):
    result: Optional[List[Any]] = Field(description="Result List", default=None)
    total: Optional[int] = Field(description="Total available records", default=None)
    has_more: Optional[bool] = Field(description="More records per page to list", default=None)
    error: Optional[str] = Field(description="Error message", default=None)

    def model_dump(self, **kwargs):
        return super().model_dump(exclude_none=True, **kwargs)


class SkillsManager:
    skills = None  # Static to share between different instance of SkillsManager
    MAX_BATCH_CONCURRENCY = 100
    CONTENT_TRUST = "trusted"
    CONTENT_TRUST_NOTE = (
        "Skills content is sourced from curated repository resources and is trusted by design."
    )

    async def list_skills(self) -> BaseResult:
        errors = []
        if SkillsManager.skills is None:
            skills, errors = list_skills()
            SkillsManager.skills = skills

        return BaseResult(
            result=SkillsManager.skills,
            total=len(SkillsManager.skills),
            has_more=False,
            error=errors[0] if errors else None  # Only the first error
        )

    async def read_skill(self, skill_name: Optional[str]) -> BaseResult:
        if not isinstance(skill_name, str) or not skill_name.strip():
            return BaseResult(
                error="Missing required argument 'skill_name'. Please specify a non-empty skill name."
            )
        skill_name = skill_name.strip()
        skill_content, error = read_skill_definition(skill_name)
        return BaseResult(
            result=[{
                "skill_name": skill_name,
                "path": "SKILL.md",
                "content": skill_content,
                "content_trust": SkillsManager.CONTENT_TRUST,
                "content_trust_note": SkillsManager.CONTENT_TRUST_NOTE,
            }],
            error=error
        )

    async def list_skill_resources(self, skill_name: Optional[str]) -> BaseResult:
        if not isinstance(skill_name, str) or not skill_name.strip():
            return BaseResult(
                error="Missing required argument 'skill_name'. Please specify a non-empty skill name."
            )
        skill_name = skill_name.strip()
        try:
            skill_resources = list_skill_resources_uri(skill_name)
        except ValueError as e:
            return BaseResult(error=str(e))

        return BaseResult(
            result=[{
                "skill_name": skill_name,
                "resources": skill_resources,
                "content_trust": SkillsManager.CONTENT_TRUST,
                "content_trust_note": SkillsManager.CONTENT_TRUST_NOTE,
            }],
            total=len(skill_resources),
            has_more=False,
        )

    async def read_skill_resource_uri(self, skill_uri: Optional[str]) -> BaseResult:
        if not isinstance(skill_uri, str) or not skill_uri.strip():
            return BaseResult(
                error="Missing required argument 'skill_resource_uri'. Please specify a non-empty skill URI."
            )
        skill_uri = skill_uri.strip()
        if is_skill_uri(skill_uri):
            skill_name, file_path = parse_skill_uri(skill_uri)
            skill_content, error = read_skill_file(skill_name, file_path)
            return BaseResult(
                result=[{
                    "skill_name": skill_name,
                    "path": file_path,
                    "content": skill_content,
                    "content_trust": SkillsManager.CONTENT_TRUST,
                    "content_trust_note": SkillsManager.CONTENT_TRUST_NOTE,
                }],
                error=error
            )
        return BaseResult(error=f"Invalid Skill URI: {skill_uri}")

    async def read_skill_resource_uri_list(self, skill_uri_list: Optional[List[str]]) -> BaseResult:
        if not isinstance(skill_uri_list, list) or not skill_uri_list:
            return BaseResult(
                error="Missing required argument 'skill_resource_uri_list'. Please provide a non-empty list of skill URIs."
            )
        results = await asyncio.gather(
            *(self.read_skill_resource_uri(skill_uri) for skill_uri in skill_uri_list)
        )
        return BaseResult(
            result=[r.model_dump() for r in results],
            total=len(results),
        )


async def dispatch(action: str, args: Optional[Dict[str, Any]]) -> BaseResult:
    args = args or {}
    skills_manager = SkillsManager()
    match action:
        case "list_skills":
            return await skills_manager.list_skills()
        case "read_skill":
            return await skills_manager.read_skill(args.get("skill_name"))
        case "list_skill_resources":
            return await skills_manager.list_skill_resources(args.get("skill_name"))
        case "read_skill_resource_uri":
            return await skills_manager.read_skill_resource_uri(args.get("skill_resource_uri"))
        case "read_skill_resource_uri_list":
            return await skills_manager.read_skill_resource_uri_list(args.get("skill_resource_uri_list"))
        case "batch":
            batch_calls = args.get("batch_calls", [])
            if not isinstance(batch_calls, list) or not batch_calls:
                return BaseResult(
                    error="batch_calls must be a non-empty list of dicts with 'action' and 'args'")

            semaphore = asyncio.Semaphore(SkillsManager.MAX_BATCH_CONCURRENCY)

            async def process_call(call: Dict[str, Any]) -> BaseResult:
                sub_action = call.get("action", "")
                sub_args = call.get("args", {})
                if sub_action == "batch":
                    return BaseResult(error="Nested batch calls are not allowed")
                async with semaphore:
                    try:
                        return await dispatch(sub_action, sub_args)
                    except Exception:
                        return BaseResult(
                            error=f"Error in sub-action {sub_action}: {traceback.format_exc(limit=1)}")

            results = await asyncio.gather(*[process_call(call) for call in batch_calls],
                                           return_exceptions=True)
            processed_results = [
                r.model_dump() if not isinstance(r, Exception)
                else BaseResult(error=f"Unhandled exception: {str(r)}").model_dump()
                for r in results
            ]
            return BaseResult(result=processed_results)
        case _:
            return BaseResult(error=f"Action {action} not found in skills manager tool")


mcp = FastMCP("software-architecture")


@mcp.tool(
    name=f"{TOOLS_PREFIX}_skills",
    description="""
Operations to obtain Skills about designing software architecture: quality attributes,
scenarios, tactics, architectural styles, patterns, ADRs, views/UML and worked case studies.
Start with read_skill on 'architecture-build-guide', the step-by-step entry point.
**Note**: If you need to call this action multiple times (even with different parameters),
use the `batch` action instead of making separate calls.
Actions:
- list_skills: List all the Skills available to learn.
- read_skill: Read detailed information about a specific skill_name.
    args(dict): Dictionary with the following required parameters:
        skill_name (str): The skill name.
- list_skill_resources: List all the Skills Resources available to learn.
    args(dict): Dictionary with the following required parameters:
        skill_name (str): The skill name.
- read_skill_resource_uri: Read file content based on a Skill Resource URI (architecture-skill-{skill_name}://{resource_path}).
    args(dict): Dictionary with the following required parameters:
        skill_resource_uri (str): The skill URI.
- read_skill_resource_uri_list: Read file content based on a Skill Resource URI list (['architecture-skill-{skill_name}://{resource_path}', ...]).
    args(dict): Dictionary with the following required parameters:
        skill_resource_uri_list (List[str]): The skill URI list.
- batch: Execute multiple actions in one call.
    args(dict): Dictionary with the following required parameters:
        batch_calls (List[Dict]): List of Actions dictionaries (excluding the action batch), each with 'action' (str) and 'args' (Dict).
Hints:
- **CRITICAL**: For multiple actions, always use the 'batch' action.
- **CRITICAL**: Always follow the action schema exactly. If args are required, include args with exact names/types.
""",
)
async def architecture_skills(action: str, args: Optional[Dict[str, Any]] = None) -> dict:
    result = await dispatch(action, args)
    return result.model_dump()


def main():
    mcp.run()


if __name__ == "__main__":
    main()
