---
name: defillama
description: DefiLlama DeFi analytics and API. Use for TVL data, protocol metrics, token prices, yields, fees, bridges, and decentralized finance analytics.
---

# Defillama Skill

Comprehensive assistance with defillama development, generated from official documentation.

## When to Use This Skill

This skill should be triggered when:
- Working with defillama
- Asking about defillama features or APIs
- Implementing defillama solutions
- Debugging defillama code
- Learning defillama best practices

## Quick Reference

### Common Patterns

*Quick reference patterns will be added as you use the skill.*

### Example Code Patterns

**Example 1** (excel):
```excel
=DEFILLAMA("price", "Bitcoin")
```

**Example 2** (json):
```json
"chains": [
  "ethereum",
  "binance-smart-chain",
  "polygon",
  "zklink",  // Add your new blockchain here. 
  "fraxtal",
  "zksync"
]
```

**Example 3** (javascript):
```javascript
const { uniTvlExport } = require('../helper/unknownTokens')
const chain = 'yourChain'
const factory = '0x...' // v2 factory address

module.exports = uniTvlExport(chain, factory)
```

**Example 4** (javascript):
```javascript
const response = await api.call({<params>})
```

## Reference Files

This skill includes comprehensive documentation in `references/`:

- **api.md** - Api documentation
- **faq.md** - Faq documentation
- **getting_started.md** - Getting Started documentation
- **other.md** - Other documentation
- **tvl.md** - Tvl documentation

Use `view` to read specific reference files when detailed information is needed.

## Working with This Skill

### For Beginners
Start with the getting_started or tutorials reference files for foundational concepts.

### For Specific Features
Use the appropriate category reference file (api, guides, etc.) for detailed information.

### For Code Examples
The quick reference section above contains common patterns extracted from the official docs.

## Resources

### references/
Organized documentation extracted from official sources. These files contain:
- Detailed explanations
- Code examples with language annotations
- Links to original documentation
- Table of contents for quick navigation

### scripts/
Add helper scripts here for common automation tasks.

### assets/
Add templates, boilerplate, or example projects here.

## Notes

- This skill was automatically generated from official documentation
- Reference files preserve the structure and examples from source docs
- Code examples include language detection for better syntax highlighting
- Quick reference patterns are extracted from common usage examples in the docs

## Updating

To refresh this skill with updated documentation:
1. Re-run the scraper with the same configuration
2. The skill will be rebuilt with the latest information
