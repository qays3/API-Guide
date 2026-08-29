from typing import Any, Dict, List

from pydantic import BaseModel, Field


class Command(BaseModel):
    tool: str
    title: str
    intent: str
    command: str
    retrieves: str
    runnable: bool = False


class HttpDetail(BaseModel):
    transport: str
    methods: List[str]
    request_headers: List[str]
    response_headers: List[str]
    status_codes: List[Dict[str, str]]
    sample_request: str
    sample_response: str


class AuthDetail(BaseModel):
    summary: str
    schemes: List[Dict[str, str]]
    oauth_flows: List[Dict[str, str]]
    authorization: List[str]
    hardening: List[str]


class ApiStyle(BaseModel):
    slug: str
    name: str
    category: str
    tagline: str
    description: str
    used_for: List[str]
    strengths: List[str]
    tradeoffs: List[str]
    live_endpoints: List[Dict[str, str]]
    http: HttpDetail
    auth: AuthDetail
    commands: List[Command]
    local_commands: List[Command]
    playground: Dict[str, Any]
    diagram: str


class ApiStyleSummary(BaseModel):
    slug: str
    name: str
    category: str
    tagline: str
    diagram: str


class ToolFlag(BaseModel):
    flag: str
    purpose: str
    example: str = ""
    retrieves: str = ""
    runnable: bool = False


class ToolFeatureGroup(BaseModel):
    group: str
    flags: List[ToolFlag]


class Tool(BaseModel):
    key: str
    name: str
    summary: str
    prompt: str = ""
    version_hint: str
    strengths: List[str]
    limits: List[str]
    features: List[ToolFeatureGroup]


class Catalog(BaseModel):
    project: str
    version: str
    categories: List[Dict[str, str]]
    styles: List[ApiStyleSummary] = Field(default_factory=list)
