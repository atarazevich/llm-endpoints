from typing import Optional, Dict, Any
from app.models import ModelChoice

class ModelSelector:
    """Handles model selection logic"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.model_mapping = self._build_model_mapping()
    
    def select(self, requested_model: Optional[ModelChoice]) -> str:
        """Select appropriate model based on request and config"""
        if requested_model is None or requested_model == ModelChoice.DEFAULT:
            return self._get_default_model()
        
        return self.model_mapping.get(
            requested_model, 
            self._get_default_model()
        )
    
    def _build_model_mapping(self) -> Dict[ModelChoice, str]:
        """Build mapping from ModelChoice enum to actual model names"""
        return {
            ModelChoice.GPT4: "gpt-4",
            ModelChoice.GPT35_TURBO: "gpt-3.5-turbo",
            ModelChoice.CLAUDE_3: "claude-3-sonnet"
        }
    
    def _get_default_model(self) -> str:
        """Get default model from config"""
        primary_target = next(
            (t for t in self.config['targets'] if t['name'] == 'primary'),
            self.config['targets'][0]
        )
        return primary_target['model']