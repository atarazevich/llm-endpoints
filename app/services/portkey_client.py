from typing import Dict, Any
import os
from portkey_ai import Portkey
from openai import OpenAI
import logging

logger = logging.getLogger(__name__)

class PortkeyClient:
    """Manages Portkey gateway client"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.portkey = Portkey(
            api_key=os.getenv("PORTKEY_API_KEY"),
            config=self._prepare_config(config)
        )
        self._client = None
    
    def get_client(self) -> OpenAI:
        """Get OpenAI-compatible client routed through Portkey"""
        if self._client is None:
            self._client = OpenAI(
                api_key=os.getenv("PORTKEY_API_KEY"),
                base_url="https://api.portkey.ai/v1",
                default_headers=self._get_headers()
            )
            logger.info("Initialized Portkey client")
        return self._client
    
    def _prepare_config(self, config: Dict[str, Any]) -> Dict[str, Any]:
        """Prepare config for Portkey initialization"""
        # Transform YAML config to Portkey format
        prepared_config = {
            "strategy": config['strategy'],
            "targets": self._prepare_targets(config['targets']),
            "guardrails": config['guardrails'],
            "retry": config['retry'],
            "cache": {
                "mode": config['cache']['mode'],
                "ttl": config['cache']['ttl_seconds']
            },
            "timeout": config['timeout_ms']
        }
        logger.debug(f"Prepared Portkey config: {prepared_config}")
        return prepared_config
    
    def _prepare_targets(self, targets: list) -> list:
        """Prepare target configurations"""
        prepared = []
        for target in targets:
            prepared_target = {
                "provider": target['provider'],
                "model": target['model'],
                "weight": target.get('weight', 1.0),
                "override": {
                    "temperature": target.get('temperature', 0.7),
                    "max_tokens": target.get('max_tokens', 2000)
                }
            }
            
            # Add auth headers if API key is available
            api_key = target.get('api_key')
            if api_key:
                prepared_target["override"]["headers"] = {
                    "Authorization": f"Bearer {api_key}"
                }
            
            prepared.append(prepared_target)
        
        return prepared
    
    def _get_headers(self) -> Dict[str, str]:
        """Get default headers for Portkey"""
        return {
            "x-portkey-api-key": os.getenv("PORTKEY_API_KEY"),
            "x-portkey-mode": "proxy"
        }