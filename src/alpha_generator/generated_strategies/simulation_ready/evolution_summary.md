# Alpha Strategy Evolution System

This document describes the 3-generation evolutionary approach to alpha strategy development.

## Generation Structure

### Generation 1: Foundation Alphas (3 strategies)
- **Sharpe Maximum Alpha**: Optimized for maximum Sharpe ratio
- **Sharpe-Turnover Balanced Alpha**: Balanced approach with 5-layer nesting
- **Fitness Maximum Alpha**: Optimized for maximum fitness using derived variables

### Generation 2: Variants (6 strategies)
Each Generation 1 alpha produces 2 variants with ≥2 operator or time parameter changes:
- Sharpe Maximum Alpha → 2 variants
- Sharpe-Turnover Balanced Alpha → 2 variants
- Fitness Maximum Alpha → 2 variants

### Generation 3: Subvariants (12 strategies)
Each Generation 2 variant produces 2 subvariants with further refinements:
- 6 Generation 2 variants × 2 subvariants each = 12 Generation 3 strategies

## Evolution Process

Each generation builds upon the previous one by:
1. Modifying at least 2 operators
2. Adjusting time window parameters
3. Maintaining or improving performance characteristics
4. Preserving the core strategic intent

## Performance Targets by Generation

| Generation | Strategy Type | Min Sharpe | Min Fitness | Max Turnover |
|------------|---------------|------------|-------------|--------------|
| Gen 1 | Sharpe Maximum | 1.25 | 1.2 | 35% |
| Gen 1 | Balanced | 1.8 | 1.0 | 25% |
| Gen 1 | Fitness Maximum | 1.5 | 2.0 | 30% |
| Gen 2 | Variants | +0.05-0.1 | +0.05-0.1 | -1-2% |
| Gen 3 | Subvariants | +0.05-0.1 | +0.05-0.1 | -1-2% |

## Usage Instructions

To continue evolution to Generation 4, 5, 6, etc.:
1. Select 1-3 top-performing alphas from Generation 3 results
2. Copy the alpha code to the "Alpha gốc" section of the prompt
3. Run the prompt to generate the next generation

This evolutionary approach allows for systematic exploration of the alpha space while maintaining performance improvements across generations.