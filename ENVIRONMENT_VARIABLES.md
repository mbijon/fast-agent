# Environment Variables in FastAgent Configuration

FastAgent now supports environment variable resolution in YAML configuration files (`fastagent.config.yaml` and `fastagent.secrets.yaml`). This allows you to keep sensitive information like API keys out of your configuration files and manage different environments more easily.

## Syntax

FastAgent supports two formats for environment variables in YAML files:

### 1. Simple Environment Variable
```yaml
api_key: ${ENV_VAR_NAME}
```
This will be replaced with the value of the environment variable `ENV_VAR_NAME`. If the variable is not set, the placeholder will remain unchanged.

### 2. Environment Variable with Default Value
```yaml
api_key: ${ENV_VAR_NAME:default_value}
```
This will use the value of `ENV_VAR_NAME` if it exists, otherwise it will use `default_value`.

## Examples

### Basic Configuration Example

**fastagent.config.yaml:**
```yaml
# Use environment variable with default
default_model: ${DEFAULT_MODEL:haiku}

# Logger configuration with environment variables
logger:
  type: ${LOG_TYPE:file}
  level: ${LOG_LEVEL:info}
  path: ${LOG_PATH:fastagent.jsonl}
```

### API Keys in Secrets File

**fastagent.secrets.yaml:**
```yaml
# API keys from environment variables
anthropic:
  api_key: ${ANTHROPIC_API_KEY}
  base_url: ${ANTHROPIC_BASE_URL:https://api.anthropic.com}

openai:
  api_key: ${OPENAI_API_KEY}
  base_url: ${OPENAI_BASE_URL:https://api.openai.com/v1}

azure:
  api_key: ${AZURE_API_KEY}
  resource_name: ${AZURE_RESOURCE_NAME}
  azure_deployment: ${AZURE_DEPLOYMENT_NAME}
```

### MCP Server Configuration

**fastagent.config.yaml:**
```yaml
mcp:
  servers:
    filesystem:
      transport: stdio
      command: ${MCP_COMMAND:npx}
      args: 
        - ${MCP_FILESYSTEM_PACKAGE:@modelcontextprotocol/server-filesystem}
      env:
        # Pass environment variables to the server process
        API_KEY: ${SERVER_API_KEY}
        DEBUG: ${DEBUG_MODE:false}
      cwd: ${WORKING_DIR:.}
```

## Setting Environment Variables

### Linux/macOS
```bash
# Set variables for current session
export ANTHROPIC_API_KEY="sk-ant-..."
export OPENAI_API_KEY="sk-..."
export LOG_LEVEL="debug"

# Or set them when running FastAgent
ANTHROPIC_API_KEY="sk-ant-..." LOG_LEVEL="debug" fast-agent go
```

### Windows (Command Prompt)
```cmd
set ANTHROPIC_API_KEY=sk-ant-...
set OPENAI_API_KEY=sk-...
set LOG_LEVEL=debug
```

### Windows (PowerShell)
```powershell
$env:ANTHROPIC_API_KEY = "sk-ant-..."
$env:OPENAI_API_KEY = "sk-..."
$env:LOG_LEVEL = "debug"
```

### Using .env Files

You can also create a `.env` file in your project directory:

**.env:**
```bash
ANTHROPIC_API_KEY=sk-ant-...
OPENAI_API_KEY=sk-...
DEFAULT_MODEL=claude-3-opus
LOG_LEVEL=debug
```

Then load it before running FastAgent:
```bash
# Using python-dotenv
python -m dotenv run fast-agent go

# Or source it directly (Linux/macOS)
source .env && fast-agent go
```

## Best Practices

1. **Keep secrets out of version control**: Use environment variables for all sensitive information like API keys, passwords, and tokens.

2. **Use defaults wisely**: Provide sensible defaults for non-sensitive configuration that might vary between environments.

3. **Document required variables**: Create a `.env.example` file listing all required environment variables:
   ```bash
   # .env.example
   ANTHROPIC_API_KEY=your_anthropic_api_key_here
   OPENAI_API_KEY=your_openai_api_key_here
   DEFAULT_MODEL=haiku
   LOG_LEVEL=info
   ```

4. **Validate environment**: Use `fast-agent check` to verify that your configuration and environment variables are properly set.

5. **Use consistent naming**: Follow a naming convention for your environment variables, e.g., `FASTAGENT_*` prefix for all FastAgent-related variables.

## Troubleshooting

### Checking if Variables are Resolved

Run `fast-agent check` to see the current configuration status and verify that environment variables are being resolved correctly.

### Debugging Unresolved Variables

If a variable is not being resolved:
1. Check that the environment variable is set: `echo $VAR_NAME` (Linux/macOS) or `echo %VAR_NAME%` (Windows)
2. Ensure there are no typos in the variable name
3. Verify the syntax is correct: `${VAR_NAME}` or `${VAR_NAME:default}`

### Variable Not Found

If an environment variable is not set and no default is provided, the placeholder `${VAR_NAME}` will remain in the configuration. This helps identify missing variables rather than silently using empty values.

## Implementation Details

Environment variable resolution happens at configuration load time in:
- `src/mcp_agent/config.py` - Main configuration loading
- `src/mcp_agent/utils/yaml_env_resolver.py` - Resolution utility
- `src/mcp_agent/cli/commands/check_config.py` - Configuration validation

The resolution is recursive and works with:
- String values
- Lists
- Nested dictionaries
- Any combination of the above