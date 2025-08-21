import yaml
import os
from typing import Dict, Any
from pathlib import Path

class ConfigLoader:
    """Centralized configuration management"""
    
    @staticmethod
    def load_portkey_config() -> Dict[str, Any]:
        """Load Portkey configuration from YAML file"""
        # Default path
        config_path = Path(__file__).parent.parent.parent / "config" / "portkey_config.yaml"
        
        # Allow environment override for different environments
        env_config_path = os.getenv("PORTKEY_CONFIG_PATH")
        if env_config_path:
            config_path = Path(env_config_path)
        
        if not config_path.exists():
            raise FileNotFoundError(f"Config file not found: {config_path}")
        
        with open(config_path, 'r') as f:
            config = yaml.safe_load(f)
        
        # Inject API keys from environment
        config = ConfigLoader._inject_credentials(config)
        return config
    
    @staticmethod
    def _inject_credentials(config: Dict[str, Any]) -> Dict[str, Any]:
        """Inject sensitive credentials from environment variables"""
        for target in config.get('targets', []):
            if target['provider'] == 'openai':
                target['api_key'] = os.getenv('OPENAI_API_KEY')
            elif target['provider'] == 'anthropic':
                target['api_key'] = os.getenv('ANTHROPIC_API_KEY')
        
        return config
    
    @staticmethod
    def get_allowed_api_keys() -> list:
        """Get list of allowed API keys from environment"""
        keys = os.getenv("ALLOWED_API_KEYS", "")
        return [k.strip() for k in keys.split(",") if k.strip()]