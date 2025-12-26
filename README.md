# PySpice Balanced Monoblock Triode Amplifier Design Template

A Python template for analyzing and designing single-ended triode amplifiers with balanced (fully differential) outputs, suitable for audio preamplifiers and monoblock power amp driver stages using PySpice circuit simulation.

## Features

- **AC Frequency Response Analysis**: Bode plots (magnitude & phase) across audio frequency range (20 Hz - 100 kHz)
- **Balanced Output Configuration**: Both non-inverted (plate) and inverted (cathode) outputs for differential drive
- **Multiple Triode Types**: Support for 12AX7, ECC83, 12AU7, and custom triode models
- **Voltage Gain Control**: Design amplifiers with target gains from 8x to 15x via load/degeneration resistor ratios
- **Monoblock Design**: Fully differential circuit topology for single-channel operation with balanced outputs
- **Parametric Analysis**: Easily swap triode types, plate voltages, and load resistors to compare designs
- **Comprehensive Metrics**: Calculate DC gain, bandwidth, phase response, gain flatness

## Quick Start

### 1. Set Up Environment

```bash
conda env create -f environment.yml
conda activate pyspice-triode-amp
```

### 2. Run Analysis

**Default configuration (12AX7 Standard):**
```bash
python amplifier_analysis.py --output-dir results/
```

**High-gain variant (for weak sources):**
```bash
python amplifier_analysis.py --config high_gain --output-dir results/high_gain/
```

**Alternative triode types:**
```bash
python amplifier_analysis.py --config ecc83 --output-dir results/ecc83/     # ECC83 (European 12AX7)
python amplifier_analysis.py --config low_gain --output-dir results/au7/    # 12AU7 output stage
```

**Run comprehensive examples:**
```bash
python example_triode_amplifier.py
```

**View available options:**
```bash
python amplifier_analysis.py --help
```

## Predefined Configurations

| Name | Triode | Plate V | Load R | Cathode R | Av | Purpose |
|------|--------|---------|--------|-----------|-----|---------|
| **default** | 12AX7 | 330V | 180kΩ | 18kΩ | ~10x | Standard monoblock preamp |
| **high_gain** | 12AX7 | 350V | 220kΩ | 12kΩ | ~15x | Low-level MC cartridge input |
| **ecc83** | ECC83 | 330V | 180kΩ | 18kΩ | ~10x | European variant (drop-in replacement) |
| **low_gain** | 12AU7 | 330V | 100kΩ | 8.2kΩ | ~8-10x | Output buffer stage, lower impedance |

### Gain Design Equations

For a single triode with cathode degeneration:

$$A_v \approx -\frac{\mu R_{load}}{r_p + R_{load} + (\mu + 1)R_k}$$

Where:
- $\mu$ = triode amplification factor (12AX7: μ≈100; 12AU7: μ≈20)
- $r_p$ = plate resistance (12AX7: ~62kΩ)
- $R_{load}$ = load resistor
- $R_k$ = cathode degeneration resistor

For rough design: $A_v \approx 0.8 \times \frac{R_{load}}{R_k}$ when cathode is partially bypassed

## Output

Analysis produces:
- **Bode plots** (magnitude & phase for both output phases) - shows frequency response of balanced configuration
- **JSON results** - all metrics, raw frequency response data, and configuration

For each analysis, the script generates:
  - `*_bode.png` - Magnitude and phase plots for non-inverted (plate) and inverted (cathode) outputs
  - `*_results.json` - Complete frequency response data and measured metrics

## Circuit Architecture

### Balanced Monoblock Topology

```
Input Signal
    │
    ├──[Rgrid]──┐
    │           │
   [Coupling    ├────→ Grid of Triode
    Cap]        │
    │         [Leak R]
    └──────────┴─── GND

          +330V
            │
         [Rplate]
            │
        Triode (Plate) ──┬─────── Output_P (Non-inverted, Plate)
            │            │
         [Cathode]   [Load R]
            │            │
        [Rk||Ck]        GND
            │
            ├─────── Output_N (Inverted, Cathode)
            │
           GND
```

**Key features:**
- **Single triode stage** with cathode resistor degeneration
- **Fully differential outputs**: Non-inverted from plate, inverted from cathode
- **Monoblock design**: Single channel for driving balanced push-pull output stages
- **AC coupling**: Input and output coupling for DC blocking
- **Cathode bypass**: Frequency-dependent degeneration for extended bandwidth

### Design Parameters

**Triode selection:**
- **12AX7**: High μ (≈100), high Zout, suitable for preamp stages
- **ECC83**: European equivalent to 12AX7, identical characteristics
- **12AU7**: Lower μ (≈20), lower Zout, suitable for output buffers

**Gain adjustment:**
- Target gain determined by ratio of load to cathode resistor
- Cathode degeneration reduces gain but improves linearity and bandwidth
- Cathode bypass capacitor restores AC gain for audio frequencies

## Module API

### Main Classes

#### `TriodeAmplifierConfig`
Defines triode amplifier parameters and calculates theoretical gain.

```python
from amplifier_analysis import TriodeAmplifierConfig, analyze_amplifier

config = TriodeAmplifierConfig(
    name="My Triode Amp",
    triode_model="12AX7",
    plate_voltage_v=330,
    plate_resistor_ohm=180e3,
    cathode_resistor_ohm=18e3,
    cathode_capacitor_farad=10e-6,
    grid_bias_v=-2.0,
    input_impedance_ohm=100e3,
    grid_resistor_ohm=1e6
)

results = analyze_amplifier(config, output_dir='results/')
```

### Key Functions

- `create_triode_amplifier_circuit(config)` - Creates PySpice circuit with behavioral triode
- `run_ac_analysis(circuit)` - Frequency sweep (20 Hz - 100 kHz) with balanced outputs
- `calculate_amplifier_metrics(config, frequencies, gain_db, phase_deg)` - DC gain, bandwidth, phase response
- `plot_frequency_response()` - Bode plot generation for both output phases
- `analyze_amplifier()` - Complete analysis pipeline

## Design Guide

### Selecting Load and Cathode Resistors

**Voltage gain approximation:**

$$A_v \approx 0.8 \times \frac{R_{load}}{R_{cathode}}$$

(Factor of 0.8 accounts for plate resistance and bypass effects)

**Design examples:**

| Target Av | Rload | Rk | Notes |
|-----------|-------|-----|-------|
| 5x | 100k | 27k | Very stable, low distortion |
| 8x | 120k | 15k | Good balance of gain and linearity |
| 10x | 180k | 18k | Standard preamp configuration |
| 15x | 220k | 15k | High gain, needs careful biasing |

**Practical constraints:**
- Rload > 100kΩ: Reduces tube current, lower power dissipation
- Rk > 10kΩ: Provides good degeneration for stability
- Bypass capacitor: 10-22µF for audio bandwidth extension

### Biasing

Fixed grid bias voltage (typically -1 to -2.5V) is set to:
1. Establish quiescent plate current (Iq) for desired operating point
2. Provide adequate swing headroom before grid current
3. Minimize distortion at specified signal levels

**For 12AX7 at 330V supply:**
- Bias = -2V typical provides Iq ≈ 1mA with 180k load
- More negative bias → lower Iq, more efficiency but reduced dynamic range
- Less negative bias → higher Iq, more headroom, more power dissipation

## Requirements

- Python 3.11+
- PySpice (ngspice backend)
- numpy, scipy, matplotlib
- pytest (for testing)

## Testing

```bash
pytest tests/ -v
```

## Architecture Overview

The project consists of:

- **amplifier_analysis.py** - Main module for triode amplifier analysis
- **example_triode_amplifier.py** - Comprehensive examples with multiple tube types
- **configs.json** - Predefined configurations for common triode types
- **tests/** - Test suite for circuit generation and analysis

## Notes

- Triode model is a simplified behavioral model suitable for frequency response analysis
- For harmonic distortion analysis, use SPICE transient analysis (see run_transient_analysis)
- Balanced outputs simulate both non-inverted and inverted phases for full differential drive
- Frequency range: 20 Hz to 100 kHz suitable for audio preamplifier applications

## Extending the Template

To modify or extend this design:

1. **Add new triode types**: Define in configs.json with appropriate parameters
2. **Modify gain**: Adjust plate_resistor_ohm and cathode_resistor_ohm ratio
3. **Change operating point**: Modify plate_voltage_v and grid_bias_v
4. **Multi-stage design**: Create a chain of TriodeAmplifierConfig objects
5. **Different topologies**: Modify create_triode_amplifier_circuit() to add:
   - Interstage transformer coupling
   - Capacitive coupling networks
   - Parallel tube configurations
   - Push-pull output stages
   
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
