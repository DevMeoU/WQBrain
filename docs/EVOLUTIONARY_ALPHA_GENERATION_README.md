# Evolutionary Alpha Generation System

This system implements a 3-generation evolutionary approach to alpha strategy development for WorldQuant BRAIN.

## System Overview

The system generates alpha strategies following a specific evolutionary approach with 3 generations:

1. **Generation 1**: 3 foundation alphas with specific performance characteristics
   - Sharpe Maximum Alpha
   - Sharpe-Turnover Balanced Alpha
   - Fitness Maximum Alpha

2. **Generation 2**: 6 variants (2 of each Generation 1 alpha)

3. **Generation 3**: 12 subvariants (2 of each Generation 2 variant)

## Features

- **Auto-Scoring**: Each alpha is automatically scored with Sharpe, Fitness, and Turnover metrics
- **Performance Labels**: Alphas are labeled as 🔥 (Very Promising), 👍 (Good), or ⚠ (Needs Consideration)
- **Evolutionary Approach**: Each generation builds upon the previous one with modifications
- **Configurable**: System behavior can be customized through configuration files

## Requirements

- Python 3.7+
- Standard library dependencies only

## Usage

### Run Complete Evolutionary Process

```bash
python run_evolutionary_alpha_generation.py
```

This will generate all 3 generations of alphas and save them to:
`src/alpha_generator/generated_strategies/simulation_ready/`

### Files Generated

- `evolved_generation_1.json` - Generation 1 foundation alphas (JSON format)
- `evolved_generation_1.txt` - Generation 1 foundation alphas (text format)
- `evolved_generation_2.json` - Generation 2 variants (JSON format)
- `evolved_generation_2.txt` - Generation 2 variants (text format)
- `evolved_generation_3.json` - Generation 3 subvariants (JSON format)
- `evolved_generation_3.txt` - Generation 3 subvariants (text format)
- `evolved_alphas_complete.json` - All generations in a single file

### Continue Evolution

To continue the evolution to Generation 4, 5, 6, etc.:

1. Select 1-3 top-performing alphas from Generation 3 results
2. Copy the alpha expressions to the "Alpha gốc" section
3. Run the prompt to generate the next generation

## Alpha Types and Requirements

### Sharpe Maximum Alpha
- ≥ 120 characters
- ≥ 4 different operators (`rank`, `ts_rank`, `decay_linear`, `correlation`, `scale`, etc.)
- Highest Sharpe ratio
- Fitness > 1.2
- Turnover < 0.35

### Sharpe-Turnover Balanced Alpha
- ≥ 130 characters
- ≥ 5 nesting layers
- Combines price + volume
- Sharpe > 1.8
- Turnover < 0.25
- Fitness > 1.0
- Uses smoothing functions (`decay_linear`, `ts_mean`) with period ≥ 20

### Fitness Maximum Alpha
- ≥ 120 characters
- Uses derived variables (`returns`, `vwap`, `adv20`, `high`, `low`)
- ≥ 3 normalization functions (`rank`, `scale`, `zscore`)
- ≥ 2 correlation functions (`correlation`, `covariance`)
- Fitness > 2.0
- Sharpe > 1.5
- Turnover < 0.3

## Output Format

Each alpha is output in the following format:

```
{expression} | {label} Sharpe: {score}/5, Fitness: {score}/3, Turnover: {score}/3 - {explanation}
```

### Labels
- 🔥 Very Promising: Sharpe ≥ 4, Fitness ≥ 2, Turnover ≤ 1.5
- 👍 Good: Sharpe ≥ 3, Fitness ≥ 1.5, Turnover ≤ 2
- ⚠ Needs Consideration: Below the above thresholds but with unique ideas

## Configuration

The system can be configured through `config/evolutionary_alpha_config.json`:

- Performance targets for each alpha type
- Allowed operators and functions
- Scoring thresholds
- Output format settings

## Integration with Brainiac

The generated alphas are saved in JSON format compatible with the Brainiac system and can be directly used in the simulation pipeline.