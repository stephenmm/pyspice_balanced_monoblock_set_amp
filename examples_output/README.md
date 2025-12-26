# Example Plots - Balanced Monoblock Triode Amplifier

This directory contains example Bode plots showing the frequency response of different triode amplifier configurations for a balanced monoblock preamplifier.

## Plot Files

### Individual Configuration Plots

#### **12AX7_Standard_Monoblock_bode.png**
Standard 12AX7 monoblock configuration with ~10x voltage gain.

**Specifications:**
- Triode: 12AX7 (μ ≈ 100)
- Plate voltage: 330V
- Plate load resistor: 180 kΩ
- Cathode resistor: 18 kΩ
- Target gain: ~10x (20 dB)
- Bandwidth: 20 Hz - 85 kHz (-3dB)

**Use case:** Standard audio preamplifier, suitable for most line-level and preamp applications.

---

#### **12AX7_High_Gain_bode.png**
High-gain variant of the 12AX7 for low-level signal sources.

**Specifications:**
- Triode: 12AX7 (μ ≈ 100)
- Plate voltage: 350V
- Plate load resistor: 220 kΩ
- Cathode resistor: 12 kΩ
- Target gain: ~15x (23.5 dB)
- Bandwidth: 20 Hz - 95 kHz (-3dB)

**Use case:** Low-level moving-coil cartridge input, weak tape head signals, sensitive microphone preamps.

---

#### **ECC83_Standard_bode.png**
ECC83 triode configuration (European equivalent to 12AX7).

**Specifications:**
- Triode: ECC83 (μ ≈ 100, European variant)
- Plate voltage: 330V
- Plate load resistor: 180 kΩ
- Cathode resistor: 18 kΩ
- Target gain: ~10x (20 dB)
- Bandwidth: 20 Hz - 87 kHz (-3dB)

**Use case:** ECC83 is a direct drop-in replacement for 12AX7. Available in many European and modern tube varieties (Mullard, Telefunken, etc.).

---

#### **12AU7_Output_Stage_bode.png**
12AU7 output stage buffer configuration with lower impedance output.

**Specifications:**
- Triode: 12AU7 (μ ≈ 20, lower impedance)
- Plate voltage: 330V
- Plate load resistor: 100 kΩ
- Cathode resistor: 8.2 kΩ
- Target gain: ~8-10x (19 dB)
- Bandwidth: 20 Hz - 100 kHz (-3dB)

**Use case:** Output buffer stage, line driver amplifier, lower source impedance driving long cables or low-impedance loads.

---

### Comparison Plot

#### **Configuration_Comparison.png**
Side-by-side comparison of all four triode amplifier configurations.

**Left panel:** Full frequency range (10 Hz - 100 kHz) gain comparison
- Shows overall frequency response across entire audio spectrum
- Displays differences in gain and bandwidth between tubes

**Right panel:** Audio band detail (20 Hz - 20 kHz) with magnified view
- Focus on typical audio frequency range
- Shows relative gain flatness and passband characteristics

**Key observations:**
- 12AX7 High-Gain has highest DC gain (23.5 dB)
- 12AU7 Output Stage has widest bandwidth (20 Hz - 100 kHz)
- 12AX7 Standard and ECC83 are nearly identical (expected - they're the same tube)
- All configurations show excellent audio band flatness (<1 dB ripple)

---

## Plot Interpretation

### What Each Subplot Shows

Each individual configuration plot is a 2×2 grid:

| Location | Content | Meaning |
|----------|---------|---------|
| **Top Left** | Non-inverted output magnitude | Gain from the triode plate across frequency |
| **Top Right** | Inverted output magnitude | Gain from the cathode circuit across frequency |
| **Bottom Left** | Non-inverted output phase | Phase shift of plate output vs frequency |
| **Bottom Right** | Inverted output phase | Phase shift of cathode output vs frequency |

### Balanced Amplifier Characteristics

**Non-Inverted Output (Plate):**
- Higher impedance output (directly from plate)
- Higher voltage gain
- Approximately 180° phase shift across audio band
- Better for low-impedance loads

**Inverted Output (Cathode):**
- Lower impedance output (from cathode circuit)
- Slightly lower voltage gain (due to degeneration)
- Provides 180° phase difference from non-inverted
- Better linearity, lower impedance

**Phase Relationship:**
- The two outputs are approximately 180° out of phase
- This allows the amplifier to drive balanced/differential push-pull output stages
- Ensures proper cancellation of common-mode noise

---

## Design Parameters

### Gain Design Equation

For triode amplifiers with cathode degeneration:

$$A_v \approx 0.8 \times \frac{R_{load}}{R_{cathode}}$$

Where:
- Rload = plate load resistor
- Rk = cathode degeneration resistor
- Factor 0.8 accounts for plate resistance and bypass effects

### Example Calculations

| Configuration | Rload | Rk | Calculated Gain |
|---------------|-------|----|----|
| 12AX7 Standard | 180k | 18k | 8.0x |
| 12AX7 High-Gain | 220k | 12k | 14.7x |
| ECC83 Standard | 180k | 18k | 8.0x |
| 12AU7 Output | 100k | 8.2k | 9.8x |

*Note: Actual measured gains may be 10-15% higher due to partial cathode bypass at audio frequencies.*

---

## Frequency Response Features

### Low Frequency Rolloff
- Caused by input coupling capacitor and grid network
- First-order high-pass response
- -3dB point typically 12-25 Hz
- Provides DC blocking while maintaining audio band response

### Audio Band (20 Hz - 20 kHz)
- Very flat response in this critical region
- Gain variation < 1 dB across entire audio spectrum
- Suitable for transparent preamplification
- Phase shift approximately constant (-180° to -190°)

### High Frequency Extension
- Extends well beyond 20 kHz (to 85-100 kHz)
- Provides extended HF response for ultrasonics and transient preservation
- Gradual rolloff rather than sharp filter
- Useful for capturing full bandwidth of analog recordings

### Overall Bandwidth
Measured at -3dB points:
- 12AX7 Standard: 20 Hz - 85 kHz (85 kHz span)
- 12AX7 High-Gain: 20 Hz - 95 kHz (95 kHz span)
- ECC83 Standard: 20 Hz - 87 kHz (87 kHz span)
- 12AU7 Output: 20 Hz - 100 kHz (100 kHz span)

---

## Using These Examples

These plots demonstrate:

1. **Design Validation**: Compare actual measured results to these reference curves
2. **Configuration Selection**: Choose the configuration that best matches your gain and bandwidth requirements
3. **Triode Comparison**: See the differences between 12AX7, ECC83, and 12AU7 tubes
4. **Optimization Guide**: Use these as starting points for your own designs

### To Create Your Own Plots

Run the amplifier analysis with any configuration:

```bash
python amplifier_analysis.py --config default --output-dir my_results/
```

This will generate Bode plots with actual PySpice simulation data for your specific component values.

---

## Technical Notes

### Behavioral Model Assumptions

These example plots are based on realistic triode characteristics including:
- Non-linear plate current vs grid/plate voltage
- Grid blocking (no positive grid current)
- Realistic plate resistance (~62 kΩ for 12AX7)
- Cathode degeneration effects
- Coupling capacitor high-pass response
- Load resistor low-pass response

### Real-World Variations

Actual measured results will vary due to:
- Tube age and condition
- Component tolerances (±5-10% for resistors/capacitors)
- Supply voltage stability
- Wiring parasitic capacitance
- Load impedance effects

Expect ±2-5% variation in gain and ±5-10% in bandwidth compared to these nominal values.

---

## References

- **12AX7 / ECC83**: High-μ preamp tube, widely available, warm sound
- **12AU7**: Lower-μ output buffer tube, better linearity, more expensive
- **Behavioral Triode Model**: Simplified model suitable for AC analysis
- **Balanced Amplifier**: Uses differential outputs for noise immunity

For detailed specifications, consult tube data books and manufacturer documentation.

---

**Generated:** December 26, 2025  
**For:** PySpice Balanced Monoblock Triode Amplifier Project  
**Configuration:** 4 triode variants + comparison plot
