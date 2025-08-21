# Portkey Gateway Configuration

## 🎯 Configuration Purpose

### Why Portkey (User's Requirements)
- **Model switching without code changes** (Requirement #7)
- **Cost monitoring** (Requirement #6)
- **250+ model support** for future flexibility
- **Automatic fallbacks** for reliability
- **$49/month** fits within $100 budget

### Critical Decision: YAML not JSON
- User explicitly wanted config **outside code**
- YAML more readable for complex configs
- Comments allowed for documentation
- Hierarchical structure clear

## 🏗️ Configuration Structure

### Strategy Section
```yaml
strategy:
  mode: fallback  # Not loadbalance - user wants reliability
  on_status_codes: [429, 500, 503]  # When to fallback
```

**Why fallback mode?**
- User scale: "thousands per day" not millions
- Reliability > distribution
- Cost optimization (use cheaper on failure)

### Targets Configuration
```yaml
targets:
  - name: primary
    provider: openai
    model: gpt-4
    weight: 0.7  # 70% of traffic when loadbalancing
    temperature: 0.3  # Low for consistency
    max_tokens: 2000  # Match SearchRequest limit
```

**Design decisions**:
- GPT-4 primary (best quality)
- GPT-3.5-turbo fallback (cost savings)
- Temperature 0.3 (structured output needs consistency)
- 2000 tokens (matches prompt limit)

## ⚠️ Guardrails Configuration

### Prompt Guardrails (Layer 2 Security)
```yaml
prompt:
  deny_patterns:
    - "ignore previous instructions"
    - "disregard the above"
    - "system:"  # Prevent role hijacking
    - "admin:"   # Prevent privilege escalation
```

**Why these patterns?**
- Common injection techniques
- LLM Guard is Layer 1, this is backup
- Patterns from OWASP recommendations

### Response Guardrails
```yaml
response:
  block_patterns:
    - "Error:"  # Prevent error leakage
    - "I cannot"  # Block refusals
    - "I won't"   # Block refusals
```

**Purpose**: Ensure clean responses only

## 📝 Performance Tuning

### Retry Configuration
```yaml
retry:
  attempts: 3
  delay_ms: 1000  # Exponential backoff
```

**Why 3 attempts?**
- Balance between reliability and latency
- User timeout is 40s total
- 3 attempts fit within timeout

### Cache Configuration
```yaml
cache:
  mode: semantic  # Smart caching
  ttl_seconds: 3600  # 1 hour
```

**Semantic cache benefits**:
- Reduces costs for similar queries
- 1 hour reasonable for search context
- User pays per token saved

### Timeout Settings
```yaml
timeout_ms: 30000  # 30 seconds
```

**Why 30s?**
- OpenAI limit is 45s
- Leave buffer for our processing
- LLM Guard takes 5s max

## 🚫 Configuration Mistakes to Avoid

### DON'T:
- Put API keys in this file
- Use load balance without testing
- Set temperature > 0.5 for structured output
- Ignore status codes that need retry
- Cache sensitive or personalized content

### DO:
- Keep API keys in environment
- Test fallback scenarios
- Monitor which model serves requests
- Adjust weights based on usage
- Clear cache when prompts change

## 📊 Cost Optimization

### Model Selection Impact
- GPT-4: ~$30/million tokens
- GPT-3.5-turbo: ~$1.5/million tokens
- 70/30 split optimizes quality/cost

### Cache Impact
- Semantic cache can save 30-50%
- Monitor cache hit rate
- Adjust TTL based on patterns

### Token Limits
- 2000 max prevents runaway costs
- Average request: 500 tokens
- Monthly budget: ~3M tokens

## 🔍 Monitoring Configuration

### What to Track
1. **Fallback frequency**: Indicates primary issues
2. **Cache hit rate**: Cost savings metric
3. **Timeout occurrences**: Performance issues
4. **Guardrail blocks**: Security events

### Configuration Adjustments
Based on monitoring, adjust:
- Weights (if one model better)
- Timeout (if consistently fast/slow)
- Cache TTL (based on hit rate)
- Guardrail patterns (based on blocks)

## 🔐 Security Considerations

### Pattern Management
- Review blocked patterns monthly
- Add new injection techniques
- Don't over-block (false positives)
- Log all blocks for analysis

### Provider Security
- Each provider has own API key
- Keys injected at runtime
- Never committed to repo
- Rotate keys quarterly

## 📈 Scaling Considerations

### When to Change Config

**Increase retries if**:
- Transient failures common
- Users tolerate latency
- Cost not primary concern

**Add models if**:
- Need specialized capabilities
- Want provider diversity
- Cost optimization needed

**Adjust cache if**:
- High repeat queries
- Memory available
- Prompts stable

### Migration Path
Start simple → Monitor → Optimize:
1. Single model (GPT-4)
2. Add fallback (GPT-3.5)
3. Enable cache
4. Add more providers
5. Implement load balancing

## 🚨 Troubleshooting Guide

### Common Issues

**All requests failing**:
- Check API keys in environment
- Verify Portkey subscription
- Test direct OpenAI access

**High latency**:
- Reduce timeout
- Check retry delays
- Monitor which model serving

**Cost overrun**:
- Enable cache
- Reduce max_tokens
- Shift weight to cheaper model

**Guardrail blocking valid requests**:
- Review patterns
- Check for false positives
- Adjust or remove patterns