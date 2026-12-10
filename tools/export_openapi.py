"""Export FastAPI OpenAPI schema to stdout for TypeScript client codegen."""

import json

from kavach_api.main import app

if __name__ == "__main__":
    print(json.dumps(app.openapi(), indent=2))
