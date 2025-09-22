"""Utility for resolving environment variables in YAML configuration files."""

import os
import re
from typing import Any


def resolve_env_vars(config_item: Any) -> Any:
    """
    Recursively resolve environment variables in config data.
    
    Supports the following formats:
    - ${ENV_VAR} - Simple environment variable reference
    - ${ENV_VAR:default_value} - Environment variable with default value
    
    Args:
        config_item: The configuration item to process (dict, list, str, or any other type)
    
    Returns:
        The configuration item with environment variables resolved
    
    Examples:
        >>> import os
        >>> os.environ['API_KEY'] = 'secret123'
        >>> resolve_env_vars('${API_KEY}')
        'secret123'
        >>> resolve_env_vars('${MISSING_VAR:default}')
        'default'
        >>> resolve_env_vars({'key': '${API_KEY}'})
        {'key': 'secret123'}
    """
    if isinstance(config_item, dict):
        return {k: resolve_env_vars(v) for k, v in config_item.items()}
    elif isinstance(config_item, list):
        return [resolve_env_vars(i) for i in config_item]
    elif isinstance(config_item, str):
        # Regex to find ${ENV_VAR} or ${ENV_VAR:default_value}
        pattern = re.compile(r"\$\{([^}]+)\}")
        
        def replace_match(match: re.Match) -> str:
            var_name_with_default = match.group(1)
            if ":" in var_name_with_default:
                var_name, default_value = var_name_with_default.split(":", 1)
                return os.getenv(var_name, default_value)
            else:
                var_name = var_name_with_default
                env_value = os.getenv(var_name)
                if env_value is None:
                    # Return the placeholder if the env var is not set and no default
                    # This preserves the original behavior and allows for debugging
                    return match.group(0)
                return env_value
        
        # Replace all occurrences
        resolved_value = pattern.sub(replace_match, config_item)
        return resolved_value
    return config_item


def load_yaml_with_env_vars(file_path: str) -> dict:
    """
    Load a YAML file and resolve environment variables.
    
    Args:
        file_path: Path to the YAML file
    
    Returns:
        The loaded YAML content with environment variables resolved
    
    Raises:
        FileNotFoundError: If the file doesn't exist
        yaml.YAMLError: If the YAML is invalid
    """
    import yaml
    
    with open(file_path, 'r', encoding='utf-8') as f:
        yaml_content = yaml.safe_load(f) or {}
    
    return resolve_env_vars(yaml_content)