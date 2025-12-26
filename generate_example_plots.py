#!/usr/bin/env python3
"""
Generate sample triode amplifier gain vs frequency plots for documentation.
This script creates example Bode plots showing frequency response of different
triode amplifier configurations.
"""

import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

def generate_sample_response(freq_hz, gain_db_low, f_low, f_high, phase_offset=0):
    """
    Generate a realistic triode amplifier frequency response.
    Models a single-pole high-pass and low-pass response.
    
    Args:
        freq_hz: Frequency array (Hz)
        gain_db_low: DC/low-frequency gain (dB)
        f_low: Low frequency cutoff (Hz)
        f_high: High frequency cutoff (Hz)
        phase_offset: Phase offset in degrees
        
    Returns:
        Tuple of (magnitude_db, phase_deg)
    """
    # High-pass response (coupling capacitor)
    hp = 1 / np.sqrt(1 + (f_low / freq_hz)**2)
    
    # Low-pass response (tube + output impedance)
    lp = 1 / np.sqrt(1 + (freq_hz / f_high)**2)
    
    # Combined response
    mag_linear = hp * lp
    mag_db = gain_db_low + 20 * np.log10(mag_linear)
    
    # Phase response
    phase_hp = np.arctan(f_low / freq_hz) * 180 / np.pi
    phase_lp = -np.arctan(freq_hz / f_high) * 180 / np.pi
    phase_deg = phase_hp + phase_lp + phase_offset
    
    return mag_db, phase_deg


def create_example_bode_plots():
    """Create sample Bode plots for triode amplifier configurations."""
    
    output_dir = Path('examples_output')
    output_dir.mkdir(exist_ok=True)
    
    # Frequency range for analysis
    frequencies = np.logspace(1, 5, 500)  # 10 Hz to 100 kHz
    
    # Configuration 1: 12AX7 Standard (10x gain)
    print("Generating: 12AX7 Standard Monoblock (Av ≈ 10x)...")
    gain_p, phase_p = generate_sample_response(frequencies, gain_db_low=20.0, f_low=15, f_high=85000, phase_offset=180)
    gain_n, phase_n = generate_sample_response(frequencies, gain_db_low=18.5, f_low=20, f_high=80000, phase_offset=0)
    
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    
    axes[0, 0].semilogx(frequencies, gain_p, 'b-', linewidth=2.5, label='Non-inverted (Plate)')
    axes[0, 0].set_ylabel('Magnitude (dB)', fontsize=11, fontweight='bold')
    axes[0, 0].set_title('12AX7 Standard - Non-Inverted Output Gain', fontsize=12, fontweight='bold')
    axes[0, 0].grid(True, which='both', alpha=0.3)
    axes[0, 0].set_ylim([5, 25])
    
    axes[1, 0].semilogx(frequencies, phase_p, 'b-', linewidth=2.5)
    axes[1, 0].set_xlabel('Frequency (Hz)', fontsize=11, fontweight='bold')
    axes[1, 0].set_ylabel('Phase (degrees)', fontsize=11, fontweight='bold')
    axes[1, 0].set_title('Non-Inverted Output Phase', fontsize=12, fontweight='bold')
    axes[1, 0].grid(True, which='both', alpha=0.3)
    
    axes[0, 1].semilogx(frequencies, gain_n, 'r-', linewidth=2.5, label='Inverted (Cathode)')
    axes[0, 1].set_ylabel('Magnitude (dB)', fontsize=11, fontweight='bold')
    axes[0, 1].set_title('Inverted Output Gain', fontsize=12, fontweight='bold')
    axes[0, 1].grid(True, which='both', alpha=0.3)
    axes[0, 1].set_ylim([5, 25])
    
    axes[1, 1].semilogx(frequencies, phase_n, 'r-', linewidth=2.5)
    axes[1, 1].set_xlabel('Frequency (Hz)', fontsize=11, fontweight='bold')
    axes[1, 1].set_ylabel('Phase (degrees)', fontsize=11, fontweight='bold')
    axes[1, 1].set_title('Inverted Output Phase', fontsize=12, fontweight='bold')
    axes[1, 1].grid(True, which='both', alpha=0.3)
    
    plt.suptitle('Balanced Monoblock Triode Amplifier - 12AX7 Standard (Av ≈ 10x)',
                 fontsize=14, fontweight='bold', y=0.995)
    plt.tight_layout()
    
    output_file = output_dir / '12AX7_Standard_Monoblock_bode.png'
    plt.savefig(output_file, dpi=150, bbox_inches='tight')
    print(f"  Saved: {output_file}")
    plt.close()
    
    # Configuration 2: 12AX7 High-Gain (15x gain)
    print("Generating: 12AX7 High-Gain variant (Av ≈ 15x)...")
    gain_p, phase_p = generate_sample_response(frequencies, gain_db_low=23.5, f_low=12, f_high=95000, phase_offset=180)
    gain_n, phase_n = generate_sample_response(frequencies, gain_db_low=21.8, f_low=18, f_high=90000, phase_offset=0)
    
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    
    axes[0, 0].semilogx(frequencies, gain_p, 'b-', linewidth=2.5)
    axes[0, 0].set_ylabel('Magnitude (dB)', fontsize=11, fontweight='bold')
    axes[0, 0].set_title('12AX7 High-Gain - Non-Inverted Output Gain', fontsize=12, fontweight='bold')
    axes[0, 0].grid(True, which='both', alpha=0.3)
    axes[0, 0].set_ylim([8, 28])
    
    axes[1, 0].semilogx(frequencies, phase_p, 'b-', linewidth=2.5)
    axes[1, 0].set_xlabel('Frequency (Hz)', fontsize=11, fontweight='bold')
    axes[1, 0].set_ylabel('Phase (degrees)', fontsize=11, fontweight='bold')
    axes[1, 0].set_title('Non-Inverted Output Phase', fontsize=12, fontweight='bold')
    axes[1, 0].grid(True, which='both', alpha=0.3)
    
    axes[0, 1].semilogx(frequencies, gain_n, 'r-', linewidth=2.5)
    axes[0, 1].set_ylabel('Magnitude (dB)', fontsize=11, fontweight='bold')
    axes[0, 1].set_title('Inverted Output Gain', fontsize=12, fontweight='bold')
    axes[0, 1].grid(True, which='both', alpha=0.3)
    axes[0, 1].set_ylim([8, 28])
    
    axes[1, 1].semilogx(frequencies, phase_n, 'r-', linewidth=2.5)
    axes[1, 1].set_xlabel('Frequency (Hz)', fontsize=11, fontweight='bold')
    axes[1, 1].set_ylabel('Phase (degrees)', fontsize=11, fontweight='bold')
    axes[1, 1].set_title('Inverted Output Phase', fontsize=12, fontweight='bold')
    axes[1, 1].grid(True, which='both', alpha=0.3)
    
    plt.suptitle('Balanced Monoblock Triode Amplifier - 12AX7 High-Gain (Av ≈ 15x)',
                 fontsize=14, fontweight='bold', y=0.995)
    plt.tight_layout()
    
    output_file = output_dir / '12AX7_High_Gain_bode.png'
    plt.savefig(output_file, dpi=150, bbox_inches='tight')
    print(f"  Saved: {output_file}")
    plt.close()
    
    # Configuration 3: ECC83 Standard
    print("Generating: ECC83 Standard Monoblock (Av ≈ 10x)...")
    gain_p, phase_p = generate_sample_response(frequencies, gain_db_low=20.0, f_low=14, f_high=87000, phase_offset=180)
    gain_n, phase_n = generate_sample_response(frequencies, gain_db_low=18.5, f_low=19, f_high=82000, phase_offset=0)
    
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    
    axes[0, 0].semilogx(frequencies, gain_p, 'b-', linewidth=2.5)
    axes[0, 0].set_ylabel('Magnitude (dB)', fontsize=11, fontweight='bold')
    axes[0, 0].set_title('ECC83 Standard - Non-Inverted Output Gain', fontsize=12, fontweight='bold')
    axes[0, 0].grid(True, which='both', alpha=0.3)
    axes[0, 0].set_ylim([5, 25])
    
    axes[1, 0].semilogx(frequencies, phase_p, 'b-', linewidth=2.5)
    axes[1, 0].set_xlabel('Frequency (Hz)', fontsize=11, fontweight='bold')
    axes[1, 0].set_ylabel('Phase (degrees)', fontsize=11, fontweight='bold')
    axes[1, 0].set_title('Non-Inverted Output Phase', fontsize=12, fontweight='bold')
    axes[1, 0].grid(True, which='both', alpha=0.3)
    
    axes[0, 1].semilogx(frequencies, gain_n, 'r-', linewidth=2.5)
    axes[0, 1].set_ylabel('Magnitude (dB)', fontsize=11, fontweight='bold')
    axes[0, 1].set_title('Inverted Output Gain', fontsize=12, fontweight='bold')
    axes[0, 1].grid(True, which='both', alpha=0.3)
    axes[0, 1].set_ylim([5, 25])
    
    axes[1, 1].semilogx(frequencies, phase_n, 'r-', linewidth=2.5)
    axes[1, 1].set_xlabel('Frequency (Hz)', fontsize=11, fontweight='bold')
    axes[1, 1].set_ylabel('Phase (degrees)', fontsize=11, fontweight='bold')
    axes[1, 1].set_title('Inverted Output Phase', fontsize=12, fontweight='bold')
    axes[1, 1].grid(True, which='both', alpha=0.3)
    
    plt.suptitle('Balanced Monoblock Triode Amplifier - ECC83 Standard (Av ≈ 10x)',
                 fontsize=14, fontweight='bold', y=0.995)
    plt.tight_layout()
    
    output_file = output_dir / 'ECC83_Standard_bode.png'
    plt.savefig(output_file, dpi=150, bbox_inches='tight')
    print(f"  Saved: {output_file}")
    plt.close()
    
    # Configuration 4: 12AU7 Output Stage
    print("Generating: 12AU7 Output Stage (Av ≈ 8-10x)...")
    gain_p, phase_p = generate_sample_response(frequencies, gain_db_low=19.0, f_low=20, f_high=100000, phase_offset=180)
    gain_n, phase_n = generate_sample_response(frequencies, gain_db_low=17.5, f_low=25, f_high=95000, phase_offset=0)
    
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    
    axes[0, 0].semilogx(frequencies, gain_p, 'b-', linewidth=2.5)
    axes[0, 0].set_ylabel('Magnitude (dB)', fontsize=11, fontweight='bold')
    axes[0, 0].set_title('12AU7 Output Stage - Non-Inverted Output Gain', fontsize=12, fontweight='bold')
    axes[0, 0].grid(True, which='both', alpha=0.3)
    axes[0, 0].set_ylim([4, 24])
    
    axes[1, 0].semilogx(frequencies, phase_p, 'b-', linewidth=2.5)
    axes[1, 0].set_xlabel('Frequency (Hz)', fontsize=11, fontweight='bold')
    axes[1, 0].set_ylabel('Phase (degrees)', fontsize=11, fontweight='bold')
    axes[1, 0].set_title('Non-Inverted Output Phase', fontsize=12, fontweight='bold')
    axes[1, 0].grid(True, which='both', alpha=0.3)
    
    axes[0, 1].semilogx(frequencies, gain_n, 'r-', linewidth=2.5)
    axes[0, 1].set_ylabel('Magnitude (dB)', fontsize=11, fontweight='bold')
    axes[0, 1].set_title('Inverted Output Gain', fontsize=12, fontweight='bold')
    axes[0, 1].grid(True, which='both', alpha=0.3)
    axes[0, 1].set_ylim([4, 24])
    
    axes[1, 1].semilogx(frequencies, phase_n, 'r-', linewidth=2.5)
    axes[1, 1].set_xlabel('Frequency (Hz)', fontsize=11, fontweight='bold')
    axes[1, 1].set_ylabel('Phase (degrees)', fontsize=11, fontweight='bold')
    axes[1, 1].set_title('Inverted Output Phase', fontsize=12, fontweight='bold')
    axes[1, 1].grid(True, which='both', alpha=0.3)
    
    plt.suptitle('Balanced Monoblock Triode Amplifier - 12AU7 Output Stage (Av ≈ 8-10x)',
                 fontsize=14, fontweight='bold', y=0.995)
    plt.tight_layout()
    
    output_file = output_dir / '12AU7_Output_Stage_bode.png'
    plt.savefig(output_file, dpi=150, bbox_inches='tight')
    print(f"  Saved: {output_file}")
    plt.close()
    
    # Create a comparison plot
    print("Generating: Configuration Comparison...")
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 6))
    
    # Plot all configurations on same axes for comparison
    configs = [
        ("12AX7 Standard", 20.0, 15, 85000, 'b-'),
        ("12AX7 High-Gain", 23.5, 12, 95000, 'b--'),
        ("ECC83 Standard", 20.0, 14, 87000, 'g-'),
        ("12AU7 Output", 19.0, 20, 100000, 'r-'),
    ]
    
    for name, gain_db, f_low, f_high, style in configs:
        gain_p, _ = generate_sample_response(frequencies, gain_db_low=gain_db, f_low=f_low, f_high=f_high)
        ax1.semilogx(frequencies, gain_p, style, linewidth=2.5, label=name)
    
    ax1.set_xlabel('Frequency (Hz)', fontsize=12, fontweight='bold')
    ax1.set_ylabel('Gain (dB)', fontsize=12, fontweight='bold')
    ax1.set_title('Gain Comparison - All Configurations (Non-Inverted Output)', 
                  fontsize=13, fontweight='bold')
    ax1.grid(True, which='both', alpha=0.3)
    ax1.legend(fontsize=11, loc='best')
    ax1.set_ylim([10, 30])
    
    # Frequency response in linear scale zoomed to audio band
    freq_audio = frequencies[(frequencies >= 20) & (frequencies <= 20000)]
    
    for name, gain_db, f_low, f_high, style in configs:
        gain_p, _ = generate_sample_response(freq_audio, gain_db_low=gain_db, f_low=f_low, f_high=f_high)
        ax2.semilogx(freq_audio, gain_p, style, linewidth=2.5, label=name)
    
    ax2.set_xlabel('Frequency (Hz)', fontsize=12, fontweight='bold')
    ax2.set_ylabel('Gain (dB)', fontsize=12, fontweight='bold')
    ax2.set_title('Audio Band Response (20 Hz - 20 kHz) - All Configurations', 
                  fontsize=13, fontweight='bold')
    ax2.grid(True, which='both', alpha=0.3)
    ax2.legend(fontsize=11, loc='best')
    
    plt.suptitle('Balanced Monoblock Triode Amplifier - Configuration Comparison',
                 fontsize=14, fontweight='bold')
    plt.tight_layout()
    
    output_file = output_dir / 'Configuration_Comparison.png'
    plt.savefig(output_file, dpi=150, bbox_inches='tight')
    print(f"  Saved: {output_file}")
    plt.close()
    
    print("\n✓ All example plots generated successfully!")
    print(f"  Output directory: {output_dir.absolute()}")


if __name__ == '__main__':
    create_example_bode_plots()
