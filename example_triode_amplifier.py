#!/usr/bin/env python3
"""
Example: Using the triode amplifier analysis module programmatically.

This script demonstrates how to:
1. Create custom triode amplifier configurations
2. Run analysis on multiple triode types
3. Compare balanced output characteristics
4. Generate frequency response plots
"""

import json
from pathlib import Path
from amplifier_analysis import TriodeAmplifierConfig, analyze_amplifier


def main():
    # Create output directory
    output_dir = Path('amplifier_examples_output')
    output_dir.mkdir(exist_ok=True)

    print("=" * 80)
    print("PySpice Single-Ended Triode Amplifier - Balanced Monoblock Analysis")
    print("=" * 80)

    # Example 1: Standard 12AX7 configuration
    print("\n" + "=" * 80)
    print("Example 1: Standard 12AX7 Monoblock Preamp")
    print("=" * 80)

    config_12ax7 = TriodeAmplifierConfig(
        name="12AX7 Standard Setup",
        triode_model="12AX7",
        plate_voltage_v=330,
        plate_resistor_ohm=180e3,  # 180k load
        cathode_resistor_ohm=18e3,  # 18k cathode degeneration
        cathode_capacitor_farad=10e-6,  # 10µF bypass
        grid_bias_v=-2.0,
        input_impedance_ohm=100e3,
        grid_resistor_ohm=1e6,
        description="Standard 12AX7 preamp configuration with balanced outputs. Av ≈ 10x"
    )

    results_12ax7 = analyze_amplifier(
        config_12ax7,
        output_dir=output_dir / "12ax7_standard",
        plot=True
    )

    # Example 2: High-gain configuration for weak sources
    print("\n" + "=" * 80)
    print("Example 2: High-Gain 12AX7 (for Low-Level Sources)")
    print("=" * 80)

    config_high_gain = TriodeAmplifierConfig(
        name="12AX7 High Gain",
        triode_model="12AX7",
        plate_voltage_v=350,
        plate_resistor_ohm=220e3,  # Higher load resistance
        cathode_resistor_ohm=12e3,  # Reduced degeneration
        cathode_capacitor_farad=22e-6,  # Larger bypass cap
        grid_bias_v=-1.5,  # Less negative bias
        input_impedance_ohm=100e3,
        grid_resistor_ohm=1e6,
        description="High-gain variant for low-level MC cartridge inputs. Av ≈ 15x"
    )

    results_high_gain = analyze_amplifier(
        config_high_gain,
        output_dir=output_dir / "12ax7_high_gain",
        plot=True
    )

    # Example 3: ECC83 (European 12AX7 equivalent)
    print("\n" + "=" * 80)
    print("Example 3: ECC83 Monoblock (12AX7 Equivalent)")
    print("=" * 80)

    config_ecc83 = TriodeAmplifierConfig(
        name="ECC83 Standard Setup",
        triode_model="ECC83",
        plate_voltage_v=330,
        plate_resistor_ohm=180e3,
        cathode_resistor_ohm=18e3,
        cathode_capacitor_farad=10e-6,
        grid_bias_v=-2.0,
        input_impedance_ohm=100e3,
        grid_resistor_ohm=1e6,
        description="ECC83 (European equivalent to 12AX7). Drop-in replacement."
    )

    results_ecc83 = analyze_amplifier(
        config_ecc83,
        output_dir=output_dir / "ecc83_standard",
        plot=True
    )

    # Example 4: 12AU7 Low-Gain Output Stage
    print("\n" + "=" * 80)
    print("Example 4: 12AU7 Output Stage (Lower Impedance)")
    print("=" * 80)

    config_12au7 = TriodeAmplifierConfig(
        name="12AU7 Output Stage",
        triode_model="12AU7",
        plate_voltage_v=330,
        plate_resistor_ohm=100e3,  # Lower load for output stage
        cathode_resistor_ohm=8.2e3,  # Lower degeneration
        cathode_capacitor_farad=22e-6,
        grid_bias_v=-1.0,
        input_impedance_ohm=100e3,
        grid_resistor_ohm=1e6,
        description="12AU7 (lower mu triode) for output buffer stage. Lower impedance, Av ≈ 8-10x"
    )

    results_12au7 = analyze_amplifier(
        config_12au7,
        output_dir=output_dir / "12au7_output",
        plot=True
    )

    # Comparison summary
    print("\n" + "=" * 80)
    print("COMPARISON SUMMARY - All Configurations")
    print("=" * 80)

    all_results = {
        '12AX7 Standard': results_12ax7,
        '12AX7 High Gain': results_high_gain,
        'ECC83 Standard': results_ecc83,
        '12AU7 Output': results_12au7
    }

    print(f"\n{'Configuration':<25} {'Tube Type':<12} {'DC Gain':<12} {'BW @ -3dB':<15} {'Gain Flatness':<12}")
    print("-" * 80)

    for name, results in all_results.items():
        if 'metrics_p' in results:
            metrics = results['metrics_p']
            print(
                f"{name:<25} "
                f"{results['config']['triode_model']:<12} "
                f"{metrics['dc_gain_db']:>6.2f} dB   "
                f"{metrics['bandwidth_3db_hz']:>8.1f} Hz   "
                f"{metrics['gain_ripple_passband_db']:>6.2f} dB ripple"
            )

    print("\n" + "=" * 80)
    print("Notes:")
    print("- All configurations use balanced (fully differential) monoblock design")
    print("- Non-inverted output comes from plate; inverted from cathode")
    print("- Suitable for driving balanced push-pull output stages")
    print("- Frequency range: 20 Hz to 100 kHz")
    print("=" * 80 + "\n")

    # Save comparison data
    comparison_file = output_dir / "comparison_summary.json"
    with open(comparison_file, 'w') as f:
        json.dump(all_results, f, indent=2, default=str)
    print(f"\nSaved comparison: {comparison_file}")


if __name__ == '__main__':
    main()
