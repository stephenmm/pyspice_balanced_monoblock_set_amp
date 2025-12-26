# PySpice Audio Low-Pass Filter Analysis Template

A Python template for analyzing and designing RC low-pass filter circuits across the audio spectrum (10 Hz - 40 kHz) using PySpice circuit simulation.

## Features

- **AC Frequency Response Analysis**: Bode plots (magnitude & phase) across audio frequency range
- **Noise Analysis**: Spectral density characterization (where simulator supports it)
- **Parametric Design**: Easily swap R/C values and compare filter behaviors
- **Predefined Configurations**: Bass, Midrange, Treble, and Standard audio filter designs
- **Comprehensive Metrics**: Calculate -3dB cutoff, rolloff, gain characteristics

## Quick Start

### 1. Set Up Environment

```bash
conda env create -f environment.yml
conda activate pyspice-audio-filter
```

### 2. Run Analysis

**Default configuration (10 kHz cutoff):**
```bash
python filter_analysis.py --output-dir results/
```

**Specific filter type:**
```bash
python filter_analysis.py --config bass --output-dir results/
python filter_analysis.py --config treble --output-dir results/
```

**Custom configuration from JSON:**
```bash
python filter_analysis.py --config my_filter.json --output-dir results/
```

**View available options:**
```bash
python filter_analysis.py --help
```

## Predefined Configurations

| Name | R | C | fc (Hz) | Purpose |
|------|---|---|---------|---------|
| **default** | 10 kΩ | 1.6 nF | ~10 kHz | Standard audio prefilter |
| **bass** | 47 kΩ | 680 pF | ~5 kHz | Bass emphasis, reduced HF |
| **midrange** | 22 kΩ | 330 pF | ~22 kHz | Extended HF, speech-focused |
| **treble** | 4.7 kΩ | 1 nF | ~34 kHz | Ultra-high-frequency extension |

## Output

Analysis produces:
- **Bode plots** (magnitude & phase) - shows frequency response
- **Noise plots** - spectral density across frequency band (if supported)
- **JSON results** - all metrics, raw data, and configuration

## Circuit Diagram

```
Input ──┬──[R1]──┬──── Output
        │        │
       V1        C1
        │        │
       GND      GND
```

**Circuit topology**: Standard RC low-pass filter (1st order, -20 dB/decade rolloff)

## Module API

### Main Classes

#### `FilterConfig`
Defines filter parameters and calculates theoretical values.

```python
from filter_analysis import FilterConfig, analyze_filter

config = FilterConfig(
    name="My Filter",
    resistance_ohm=10e3,
    capacitance_farad=1.6e-9
)

results = analyze_filter(config, output_dir='results/')
```

### Key Functions

- `create_filter_circuit(config)` - Creates PySpice circuit
- `run_ac_analysis(circuit)` - Frequency sweep (10 Hz - 40 kHz)
- `run_noise_analysis(circuit)` - Noise spectral density
- `calculate_filter_metrics()` - DC gain, cutoff, rolloff, etc.
- `plot_frequency_response()` - Bode plot generation
- `analyze_filter()` - Complete analysis pipeline

## Design Guide

### Selecting R and C

Cutoff frequency: **fc = 1 / (2πRC)**

**Audio applications:**
- **Bass filtering** (remove rumble): fc = 5-20 Hz
- **Prefiltering** (anti-alias): fc = 10-22 kHz
- **Treble roll-off**: fc = 15-40 kHz

**Practical constraints:**
- Keep R < 100 kΩ for low noise
- Keep C > 100 pF to avoid parasitics
- Match standard resistor/capacitor values (E12 series)

## Requirements

- Python 3.11+
- PySpice (ngspice backend)
- numpy, scipy, matplotlib
- pytest (for testing)

## Testing

```bash
pytest tests/ -v
```

## Notes

- Noise analysis requires ngspice compiled with noise support
- Single RC stage provides -20 dB/decade rolloff (1st order)
- For steeper rolloff, cascade multiple stages
- Design is passive (no power supply needed)

## Extending the Template

To analyze more complex circuits:

1. Modify `create_filter_circuit()` to add additional components:
   - Multi-stage filters (cascade stages)
   - Active filters (op-amp based)
   - RLC filters (add series/parallel inductor)
   
2. Add new analysis types:
   - Transient analysis (step response)
   - Parametric sweeps (vary R or C)
   - Monte Carlo (tolerance analysis)

3. Add visualization:
   - Nyquist plots
   - Group delay
   - Input impedance

## License

Template provided as-is for educational and design purposes.

## References

- PySpice Documentation: https://pyspice.fabrice-salvaire.fr/
- SPICE AC Analysis: https://www.analog.com/en/resources/technical-articles/design-filters-with-spice-and-a-few-components.html
- Audio Filter Design: https://www.dsprelated.com/freebooks/filters/
