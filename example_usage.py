#!/usr/bin/env python3
"""
Example: Using the filter analysis module programmatically.

This script demonstrates how to:
1. Create custom filter configurations
2. Run analysis on multiple filters
3. Compare results
4. Generate plots
"""

import numpy as np
from pathlib import Path
from filter_analysis import FilterConfig, analyze_filter

# Create output directory
output_dir = Path('examples_output')
output_dir.mkdir(exist_ok=True)

print("PySpice Filter Analysis - Examples\n")

# Example 1: Single custom filter
print("=" * 60)
print("Example 1: Custom Filter Design")
print("=" * 60)

my_filter = FilterConfig(
    name="Custom Audio Filter",
    resistance_ohm=15e3,  # 15 kΩ
    capacitance_farad=0.68e-9,  # 680 pF
    description="Custom design for specific application"
)

results = analyze_filter(my_filter, output_dir=output_dir, plot=True)

print(f"\nCustom filter cutoff: {results['metrics']['measured_cutoff_hz']:.2f} Hz")
print(f"DC Gain: {results['metrics']['dc_gain_db']:.2f} dB")
print(f"Gain at 40 kHz: {results['metrics']['gain_at_40khz_db']:.2f} dB\n")


# Example 2: Comparing multiple designs
print("=" * 60)
print("Example 2: Compare Multiple Filter Designs")
print("=" * 60)

# Design filters targeting different cutoff frequencies
target_frequencies = {
    '5kHz': (47e3, 680e-12),
    '10kHz': (10e3, 1.6e-9),
    '20kHz': (5e3, 1.6e-9),
    '30kHz': (3.3e3, 1.6e-9),
}

comparison_results = {}

for name, (r, c) in target_frequencies.items():
    config = FilterConfig(
        name=f"Target {name}",
        resistance_ohm=r,
        capacitance_farad=c
    )
    
    results = analyze_filter(
        config,
        output_dir=output_dir / name,
        plot=True
    )
    
    comparison_results[name] = {
        'theoretical_fc': config.cutoff_frequency_hz,
        'measured_fc': results['metrics']['measured_cutoff_hz'],
        'dc_gain': results['metrics']['dc_gain_db'],
        'hf_gain': results['metrics']['gain_at_40khz_db'],
    }

print("\nComparison Summary:")
print(f"{'Name':<10} {'Theory (Hz)':<15} {'Measured (Hz)':<15} {'Error %':<10}")
print("-" * 50)
for name, data in comparison_results.items():
    error = 100 * abs(data['measured_fc'] - data['theoretical_fc']) / data['theoretical_fc']
    print(f"{name:<10} {data['theoretical_fc']:<15.0f} {data['measured_fc']:<15.0f} {error:<10.2f}")

print("\n")


# Example 3: Programmatic analysis without plots
print("=" * 60)
print("Example 3: Batch Analysis (No Plots)")
print("=" * 60)

# Analyze many configurations quickly
r_values = [4.7e3, 10e3, 22e3, 47e3]
c_values = [330e-12, 680e-12, 1e-9, 2.2e-9]

print(f"\nAnalyzing {len(r_values) * len(c_values)} combinations...")
print(f"{'R (kΩ)':<10} {'C (nF)':<10} {'fc (Hz)':<15} {'Gain @40k':<12}")
print("-" * 50)

for r in r_values:
    for c in c_values:
        config = FilterConfig(
            name=f"R{r/1e3:.1f}k_C{c/1e-9:.2f}n",
            resistance_ohm=r,
            capacitance_farad=c
        )
        
        # Analyze without plots
        results = analyze_filter(
            config,
            output_dir=None,
            plot=False
        )
        
        fc = results['metrics']['measured_cutoff_hz']
        gain_40k = results['metrics']['gain_at_40khz_db']
        
        print(f"{r/1e3:<10.1f} {c/1e-9:<10.2f} {fc:<15.0f} {gain_40k:<12.2f}")

print("\n")


# Example 4: Extract and use raw data
print("=" * 60)
print("Example 4: Working with Raw Analysis Data")
print("=" * 60)

filter_4k = FilterConfig(
    name="4kHz Filter",
    resistance_ohm=39e3,
    capacitance_farad=1e-9
)

results = analyze_filter(filter_4k, output_dir=None, plot=False)

# Access raw frequency response data
frequencies = np.array(results['frequencies'])
magnitude_db = np.array(results['magnitude_db'])
phase_deg = np.array(results['phase_deg'])

# Find frequency where gain drops to -6dB
idx_6db = np.argmin(np.abs(magnitude_db - (magnitude_db[0] - 6)))
freq_6db = frequencies[idx_6db]

# Find frequency where phase is -45°
idx_45deg = np.argmin(np.abs(phase_deg - (-45)))
freq_45deg = frequencies[idx_45deg]

print(f"Filter: {filter_4k.name}")
print(f"  -3dB frequency: {results['metrics']['measured_cutoff_hz']:.0f} Hz")
print(f"  -6dB frequency: {freq_6db:.0f} Hz")
print(f"  -45° phase frequency: {freq_45deg:.0f} Hz")

# Calculate group delay at specific frequency (simple numerical derivative)
freq_idx = len(frequencies) // 2  # Middle of range
phase_rad = np.deg2rad(phase_deg)
group_delay = -np.gradient(phase_rad, frequencies)[freq_idx] / (2 * np.pi)

print(f"  Group delay @ {frequencies[freq_idx]:.0f} Hz: {group_delay*1e6:.2f} µs")

print("\n" + "=" * 60)
print("Examples complete! Check 'examples_output/' for results.")
print("=" * 60)
