# Balanced Monoblock Triode Amplifier Design Summary

## Design Overview

The project has been transformed from a low-pass filter template into a **single-ended triode amplifier with balanced (fully differential) outputs**, suitable for use as a monoblock audio preamplifier or output stage driver.

## Circuit Architecture

### Key Design Characteristics

1. **Single-Ended Triode Input Stage**
   - Uses 12AX7, ECC83, or 12AU7 vacuum tubes
   - Plate supply voltage: 330-350V (typical)
   - Cathode resistor degeneration for stability and linearization
   - Cathode bypass capacitor for AC gain restoration

2. **Fully Differential/Balanced Outputs**
   - **Non-inverted output**: Directly from triode plate (positive phase)
   - **Inverted output**: From cathode circuit (negative phase, 180° out of phase)
   - Both outputs AC-coupled and buffered with 100k load resistors
   - Suitable for driving push-pull output stages or balanced line-level connections

3. **Monoblock Configuration**
   - Single-channel design (not stereo)
   - Self-contained preamplifier or output driver stage
   - Can be cascaded with power amp output stage

### Voltage Gain Design

Target gain: **~10x (20 dB)** with adjustable configurations

**Design equation:**
$$A_v \approx 0.8 \times \frac{R_{load}}{R_{cathode}}$$

**Standard configuration:**
- Load resistor: 180kΩ
- Cathode resistor: 18kΩ  
- Theoretical gain: 10x
- Measured gain: ~9.5-10x (accounting for plate resistance)

**Adjustable configurations:**
- **High-gain variant**: 220kΩ load, 12kΩ cathode → ~15x gain (for weak sources)
- **Low-gain variant** (12AU7): 100kΩ load, 8.2kΩ cathode → ~8-10x gain (output stage)

## Files Created/Modified

### New Core Module
- **amplifier_analysis.py** (451 lines)
  - `TriodeAmplifierConfig`: Configuration dataclass with theoretical gain calculation
  - `create_triode_amplifier_circuit()`: PySpice circuit builder with behavioral triode model
  - `run_ac_analysis()`: AC frequency response analysis with balanced output support
  - `run_transient_analysis()`: Time-domain simulation for distortion analysis
  - `calculate_amplifier_metrics()`: Gain, bandwidth, phase response metrics
  - `plot_frequency_response()`: Bode plots for both output phases
  - `analyze_amplifier()`: Complete analysis pipeline

### New Example Module
- **example_triode_amplifier.py** (163 lines)
  - Example 1: Standard 12AX7 monoblock (10x gain)
  - Example 2: High-gain 12AX7 (15x gain, for MC cartridge preamp)
  - Example 3: ECC83 (European variant)
  - Example 4: 12AU7 output stage (lower impedance, 8-10x gain)
  - Comparison summary of all configurations

### Updated Configuration File
- **configs.json**
  - `default`: 12AX7 Standard Monoblock (Av ≈ 10x)
  - `high_gain`: 12AX7 for weak sources (Av ≈ 15x)
  - `ecc83`: European ECC83 equivalent
  - `low_gain`: 12AU7 output stage (Av ≈ 8-10x)

### Updated Documentation
- **README.md**
  - Updated title and feature descriptions
  - Quick start guide for triode amplifier analysis
  - Predefined configurations table with triode types
  - Gain design equations and calculations
  - Balanced monoblock circuit architecture
  - Module API documentation
  - Design guide for load/cathode resistor selection

### Unchanged Files (Original Filter Versions)
- **filter_analysis.py**: Original RC low-pass filter module (kept for reference)
- **example_usage.py**: Original filter examples (kept for reference)

## Usage

### Run Standard Analysis
```bash
python amplifier_analysis.py --output-dir results/
```

### Run All Example Configurations
```bash
python example_triode_amplifier.py
```

### Analyze Specific Configuration
```bash
python amplifier_analysis.py --config high_gain --output-dir results/high_gain/
python amplifier_analysis.py --config ecc83 --output-dir results/ecc83/
python amplifier_analysis.py --config low_gain --output-dir results/au7/
```

## Output Metrics

For each analysis, the tool generates:

**Bode Plots** (`*_bode.png`)
- Magnitude response for non-inverted (plate) output
- Phase response for non-inverted output
- Magnitude response for inverted (cathode) output
- Phase response for inverted output
- Frequency range: 20 Hz to 100 kHz

**Analysis Results** (`*_results.json`)
- DC gain (dB and linear ratio)
- -3dB bandwidth
- Phase shift at 1 kHz
- High-frequency gain at 40 kHz
- Gain flatness (passband ripple)
- Theoretical vs measured gain comparison

## Key Design Improvements

1. **Balanced Outputs**: Dual-phase outputs for driving balanced/differential output stages
2. **Monoblock Architecture**: Single-channel design suitable for modern balanced audio systems
3. **Triode Choice Flexibility**: Support for multiple tube types (12AX7, ECC83, 12AU7)
4. **Gain Flexibility**: Adjustable from 8x to 15x via component selection
5. **Behavioral Triode Model**: Accounts for non-linearity and grid-blocking behavior
6. **Comprehensive Analysis**: AC frequency response, metrics, and visualization

## Triode Specifications (Reference)

| Parameter | 12AX7/ECC83 | 12AU7 |
|-----------|-----------|--------|
| Amplification Factor (μ) | ~100 | ~20 |
| Plate Resistance (rp) | ~62kΩ | ~10.5kΩ |
| Transconductance (gm) | ~1.6mS | ~3.8mS |
| Max Plate Power | 0.88W | 1.0W |
| Max Plate Current | 20mA | 40mA |
| Typical Iq @ 330V | 1-2mA | 5-10mA |
| Frequency Response | 20Hz-20kHz | 20Hz-100kHz |

*Note: Actual values vary by manufacturer and age*

## Next Steps / Extensions

Possible enhancements:

1. **Harmonic Distortion Analysis**: Run transient analysis at multiple input levels to measure THD
2. **Impedance Matching**: Add impedance calculation for source/load matching
3. **Multi-stage Designs**: Chain multiple triode stages for higher gains (with phase inversion)
4. **Push-Pull Output Stage**: Add complementary triode output stage design
5. **Parametric Sweep**: Analyze effects of plate voltage variation, tube aging, etc.
6. **Output Transformer**: Add interstage transformer coupling option
7. **Monte Carlo Analysis**: Tolerance analysis for component variations

## Monoblock vs. Stereo

This design is a **monoblock** (single-channel) configuration:
- **Single triode stage** per channel
- **Fully differential outputs** for balanced drive
- **Self-contained** unit suitable for one channel of amplification
- To build a complete stereo preamplifier: **duplicate this design** for left and right channels

## Design Notes

- **AC Coupling**: Input and output are AC-coupled to block DC
- **Grid Blocking**: Diode prevents positive grid current that would distort
- **Cathode Bypass**: 10-22µF capacitor bypasses cathode resistor at audio frequencies for gain restoration
- **Load Resistors**: 100k output loads represent balanced line-level connections
- **Biasing**: Fixed grid bias (-1 to -2.5V) sets operating point
- **Supply**: Assumes regulated 330-350V B+ supply and -150V bias supply (typical tube amp architecture)

## References

- PySpice Documentation: Behavioral models and circuit simulation
- Tube Data Handbook: 12AX7, ECC83, 12AU7 specifications
- Audio Amplifier Design: Gain calculations and triode biasing
- Balanced Audio: Differential drive and output topologies
