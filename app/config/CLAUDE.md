# Configuration Management

## 🎯 Configuration Philosophy

### User Requirement: "NO config objects in code"
This was a **major concern** that triggered the refactor:
- All configuration externalized to files
- Config loaded at startup only
- Services receive config via constructor
- No hardcoded values anywhere

## 🏗️ Configuration Hierarchy

### Environment Variables (.env)
**For secrets and deployment-specific values**:
- API keys (OpenAI, Portkey, Langfuse)
- Service URLs (LLM Guard endpoint)
- Allowed API keys for authentication

### YAML Files (config/)
**For complex structured configuration**:
- Portkey routing rules
- Model configurations
- Guardrail patterns
- Retry strategies

### Code Defaults
**Only for non-critical fallbacks**:
- Log levels
- Cache TTLs
- Timeout values

## ⚠️ ConfigLoader Responsibilities

### Primary Functions
1. **Load Portkey config from YAML**
   - Default path: `config/portkey_config.yaml`
   - Override via `PORTKEY_CONFIG_PATH` env var
   - Validate file exists before reading

2. **Inject credentials safely**
   - Read API keys from environment
   - Inject into config structure
   - Never log sensitive values

3. **Parse allowed API keys**
   - Comma-separated list from env
   - Strip whitespace
   - Return as list for validation

## 📝 Configuration Patterns

### Environment-based Overrides
```python
env_config_path = os.getenv("PORTKEY_CONFIG_PATH")
if env_config_path:
    config_path = Path(env_config_path)
```
Allows different configs for dev/staging/prod

### Credential Injection
```python
for target in config.get('targets', []):
    if target['provider'] == 'openai':
        target['api_key'] = os.getenv('OPENAI_API_KEY')
```
Keeps secrets out of config files

### Path Resolution
```python
config_path = Path(__file__).parent.parent.parent / "config" / "portkey_config.yaml"
```
Relative to code location, not working directory

## 🚫 Configuration Anti-patterns

### DON'T:
- Put API keys in YAML files
- Hardcode paths in services
- Load config in multiple places
- Use JSON for complex configs
- Forget config validation

### DO:
- Centralize config loading
- Validate at startup
- Fail fast on missing config
- Use type hints for config structures
- Document all config options

## 📊 Configuration Validation

### Startup Checks
1. File exists
2. Valid YAML syntax
3. Required keys present
4. API keys in environment
5. URL formats valid

### Error Handling
```python
if not config_path.exists():
    raise FileNotFoundError(f"Config file not found: {config_path}")
```
Clear error messages for ops team

## 🔍 Configuration Debugging

### Logging Strategy
- INFO: Config file loaded successfully
- DEBUG: Full config structure (minus secrets)
- ERROR: Missing files or invalid format
- WARNING: Using default values

### Common Issues
1. **File not found**: Check PORTKEY_CONFIG_PATH
2. **Invalid YAML**: Validate with yamllint
3. **Missing API key**: Check .env file
4. **Wrong provider**: Verify target configuration

## 🔐 Security Considerations

### Secret Management
- Never commit .env files
- Use .env.sample as template
- Rotate API keys regularly
- Different keys per environment

### Config File Security
- YAML files can be committed (no secrets)
- Read-only mount in Docker
- Validate untrusted config input
- Limit config file permissions

## 📈 Performance Impact

### Config Loading
- Load once at startup
- Pass to services via constructor
- No runtime reloading
- Cache parsed config in memory

### Memory Usage
- Small config objects (~1KB)
- Single instance per service
- No config duplication
- Garbage collected on shutdown