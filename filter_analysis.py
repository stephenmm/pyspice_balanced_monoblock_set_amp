#!/usr/bin/env python3
"""
RC Low-Pass Filter Audio Frequency Response and Noise Analysis

This module provides tools to simulate and analyze passive RC low-pass filters
across the audio spectrum (10 Hz - 40 kHz) using PySpice.

Usage:
    python filter_analysis.py                  # Run default analysis
    python filter_analysis.py --config custom  # Use custom configuration
    python filter_analysis.py --help           # Show help
"""

import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path
import argparse
import json
from dataclasses import dataclass, asdict
from typing import Tuple, Dict, Any

try:
    from PySpice.Spice.Netlist import Circuit
    from PySpice.Unit import *
except ImportError:
    raise ImportError(
        "PySpice not found. Install with: conda install -c conda-forge PySpice"
    )


@dataclass
class FilterConfig:
    """Configuration for RC low-pass filter."""
    name: str
    resistance_ohm: float  # Resistance in ohms
    capacitance_farad: float  # Capacitance in farads
    input_voltage_v: float = 1.0  # Input voltage magnitude for AC analysis
    description: str = ""

    @property
    def cutoff_frequency_hz(self) -> float:
        """Calculate theoretical -3dB cutoff frequency."""
        return 1.0 / (2 * np.pi * self.resistance_ohm * self.capacitance_farad)

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        d = asdict(self)
        d['cutoff_frequency_hz'] = self.cutoff_frequency_hz
        return d


def create_filter_circuit(config: FilterConfig) -> Circuit:
    """
    Create a PySpice circuit for RC low-pass filter.
    
    Circuit topology:
        Input -> R1 -> Output
                         |
                         C1
                         |
                         GND
    
    Args:
        config: FilterConfig instance with R/C values
        
    Returns:
        PySpice Circuit object
    """
    circuit = Circuit(f"RC Low-Pass Filter - {config.name}")
    
    # AC voltage source for frequency analysis (1V with AC magnitude 1)
    circuit.V(1, "input", circuit.gnd, f"{config.input_voltage_v}V ac 1")
    
    # Series resistor (in ohms)
    circuit.R(1, "input", "output", f"{config.resistance_ohm}")
    
    # Shunt capacitor to ground (in farads)
    circuit.C(1, "output", circuit.gnd, f"{config.capacitance_farad}")
    
    return circuit


def run_ac_analysis(
    circuit: Circuit, 
    start_freq_hz: float = 10,
    stop_freq_hz: float = 40e3,
    points_per_decade: int = 50
) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """
    Run AC frequency sweep analysis.
    
    Args:
        circuit: PySpice circuit object
        start_freq_hz: Start frequency in Hz
        stop_freq_hz: Stop frequency in Hz
        points_per_decade: Points per decade (logarithmic spacing)
        
    Returns:
        Tuple of (frequencies, magnitude_db, phase_deg)
    """
    simulator = circuit.simulator(temperature=25, nominal_temperature=25)
    analysis = simulator.ac(
        start_frequency=start_freq_hz,
        stop_frequency=stop_freq_hz,
        number_of_points=points_per_decade,
        variation='dec'  # Decade logarithmic
    )
    
    frequencies = np.array(analysis.frequency)
    v_out = np.array(analysis.nodes['output'])
    
    magnitude_db = 20 * np.log10(np.abs(v_out))
    phase_deg = np.angle(v_out, deg=True)
    
    return frequencies, magnitude_db, phase_deg


def run_noise_analysis(
    circuit: Circuit,
    start_freq_hz: float = 10,
    stop_freq_hz: float = 40e3,
    points_per_decade: int = 50
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Run noise analysis across frequency band.
    
    Note: PySpice noise analysis requires specific simulator support.
    This is a placeholder showing the intended pattern; actual implementation
    may require enabling noise sources in the circuit.
    
    Args:
        circuit: PySpice circuit object
        start_freq_hz: Start frequency in Hz
        stop_freq_hz: Stop frequency in Hz
        points_per_decade: Points per decade (logarithmic spacing)
        
    Returns:
        Tuple of (frequencies, noise_spectral_density)
    """
    try:
        simulator = circuit.simulator(temperature=25, nominal_temperature=25)
        analysis = simulator.noise(
            output_node='output',
            input_source='V1',
            start_frequency=start_freq_hz,
            stop_frequency=stop_freq_hz,
            number_of_points=points_per_decade,
            variation='dec'
        )
        
        frequencies = np.array(analysis.frequency)
        v_noise = np.array(analysis['v(output)'])
        return frequencies, v_noise
    except Exception as e:
        print(f"Warning: Noise analysis not available: {e}")
        print("Noise analysis requires ngspice compiled with noise support.")
        return None, None


def calculate_filter_metrics(
    frequencies: np.ndarray,
    magnitude_db: np.ndarray,
    config: FilterConfig
) -> Dict[str, float]:
    """
    Calculate key filter metrics.
    
    Args:
        frequencies: Frequency array in Hz
        magnitude_db: Magnitude response in dB
        config: FilterConfig with theoretical values
        
    Returns:
        Dictionary of calculated metrics
    """
    # Find -3dB point
    max_magnitude = np.max(magnitude_db)
    cutoff_idx = np.argmin(np.abs(magnitude_db - (max_magnitude - 3)))
    measured_cutoff_hz = frequencies[cutoff_idx]
    
    # DC gain
    dc_gain_db = magnitude_db[0]
    
    # Gain at Nyquist (40 kHz)
    nyquist_gain_db = magnitude_db[-1]
    
    # Theoretical cutoff
    theoretical_cutoff = config.cutoff_frequency_hz
    
    return {
        'dc_gain_db': float(dc_gain_db),
        'measured_cutoff_hz': float(measured_cutoff_hz),
        'theoretical_cutoff_hz': float(theoretical_cutoff),
        'cutoff_error_percent': float(
            100 * abs(measured_cutoff_hz - theoretical_cutoff) / theoretical_cutoff
        ),
        'gain_at_40khz_db': float(nyquist_gain_db),
        'rolloff_db_decade': float(
            (magnitude_db[-1] - magnitude_db[len(magnitude_db)//2]) / 
            np.log10(frequencies[-1] / frequencies[len(frequencies)//2])
        )
    }


def plot_frequency_response(
    frequencies: np.ndarray,
    magnitude_db: np.ndarray,
    phase_deg: np.ndarray,
    config: FilterConfig,
    output_path: Path = None
) -> None:
    """
    Generate Bode plots (magnitude and phase).
    
    Args:
        frequencies: Frequency array in Hz
        magnitude_db: Magnitude response in dB
        phase_deg: Phase response in degrees
        config: FilterConfig for title
        output_path: Optional path to save figure
    """
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 8))
    
    # Magnitude plot
    ax1.semilogx(frequencies, magnitude_db, 'b-', linewidth=2)
    ax1.axhline(y=max(magnitude_db) - 3, color='r', linestyle='--', 
                label='-3dB point', alpha=0.7)
    ax1.set_ylabel('Magnitude (dB)', fontsize=11)
    ax1.set_title(f'Frequency Response - {config.name}', fontsize=12, fontweight='bold')
    ax1.grid(True, which='both', alpha=0.3)
    ax1.legend()
    
    # Phase plot
    ax2.semilogx(frequencies, phase_deg, 'g-', linewidth=2)
    ax2.set_ylabel('Phase (degrees)', fontsize=11)
    ax2.set_xlabel('Frequency (Hz)', fontsize=11)
    ax2.grid(True, which='both', alpha=0.3)
    
    plt.tight_layout()
    
    if output_path:
        plt.savefig(output_path, dpi=150, bbox_inches='tight')
        print(f"Saved frequency response plot: {output_path}")
    else:
        plt.show()
    
    plt.close()


def plot_noise_response(
    frequencies: np.ndarray,
    noise_spectral_density: np.ndarray,
    config: FilterConfig,
    output_path: Path = None
) -> None:
    """
    Generate noise spectral density plot.
    
    Args:
        frequencies: Frequency array in Hz
        noise_spectral_density: Noise in V/√Hz
        config: FilterConfig for title
        output_path: Optional path to save figure
    """
    if noise_spectral_density is None:
        print("Skipping noise plot - noise analysis not available")
        return
    
    fig, ax = plt.subplots(figsize=(12, 6))
    
    # Convert to dB (reference 1 V/√Hz)
    noise_db = 20 * np.log10(np.abs(noise_spectral_density) + 1e-15)
    
    ax.loglog(frequencies, np.abs(noise_spectral_density), 'r-', linewidth=2)
    ax.set_ylabel('Noise Spectral Density (V/√Hz)', fontsize=11)
    ax.set_xlabel('Frequency (Hz)', fontsize=11)
    ax.set_title(f'Noise Response - {config.name}', fontsize=12, fontweight='bold')
    ax.grid(True, which='both', alpha=0.3)
    
    plt.tight_layout()
    
    if output_path:
        plt.savefig(output_path, dpi=150, bbox_inches='tight')
        print(f"Saved noise plot: {output_path}")
    else:
        plt.show()
    
    plt.close()


def analyze_filter(
    config: FilterConfig,
    output_dir: Path = None,
    plot: bool = True
) -> Dict[str, Any]:
    """
    Complete analysis pipeline for RC low-pass filter.
    
    Args:
        config: FilterConfig instance
        output_dir: Optional directory to save plots and results (defaults to ~/results/pyspice_low_pass_filter)
        plot: Whether to generate plots
        
    Returns:
        Dictionary with analysis results
    """
    # Default output directory
    if output_dir is None:
        output_dir = Path.home() / "results" / "pyspice_low_pass_filter"
    
    print(f"\n{'='*60}")
    print(f"Analyzing: {config.name}")
    print(f"{'='*60}")
    print(f"R = {config.resistance_ohm:.1f} Ω")
    print(f"C = {config.capacitance_farad:.2e} F")
    print(f"Theoretical fc = {config.cutoff_frequency_hz:.2f} Hz\n")
    
    # Create circuit
    circuit = create_filter_circuit(config)
    
    # AC analysis
    print("Running AC analysis (10 Hz - 40 kHz)...")
    frequencies, magnitude_db, phase_deg = run_ac_analysis(circuit)
    
    # Calculate metrics
    metrics = calculate_filter_metrics(frequencies, magnitude_db, config)
    
    print(f"Results:")
    print(f"  DC Gain: {metrics['dc_gain_db']:.2f} dB")
    print(f"  Measured -3dB: {metrics['measured_cutoff_hz']:.2f} Hz")
    print(f"  Cutoff Error: {metrics['cutoff_error_percent']:.2f}%")
    print(f"  Gain @ 40 kHz: {metrics['gain_at_40khz_db']:.2f} dB")
    print(f"  Rolloff: {metrics['rolloff_db_decade']:.1f} dB/decade\n")
    
    # Noise analysis (optional)
    print("Running noise analysis...")
    frequencies_noise, noise_sd = run_noise_analysis(circuit)
    
    # Generate plots
    if plot and output_dir:
        output_dir.mkdir(parents=True, exist_ok=True)
        plot_frequency_response(
            frequencies, magnitude_db, phase_deg, config,
            output_dir / f"{config.name}_bode.png"
        )
        if noise_sd is not None:
            plot_noise_response(
                frequencies_noise, noise_sd, config,
                output_dir / f"{config.name}_noise.png"
            )
    elif plot:
        plot_frequency_response(frequencies, magnitude_db, phase_deg, config)
    
    results = {
        'config': config.to_dict(),
        'metrics': metrics,
        'frequencies': frequencies.tolist(),
        'magnitude_db': magnitude_db.tolist(),
        'phase_deg': phase_deg.tolist(),
    }
    
    if noise_sd is not None:
        results['noise_spectral_density'] = noise_sd.tolist()
    
    return results


def main():
    parser = argparse.ArgumentParser(
        description='RC Low-Pass Filter Audio Analysis'
    )
    parser.add_argument(
        '--config',
        type=str,
        default='default',
        help='Configuration name (default, bass, midrange, treble) or path to JSON'
    )
    parser.add_argument(
        '--output-dir',
        type=Path,
        default=None,
        help='Directory to save plots and results'
    )
    parser.add_argument(
        '--no-plot',
        action='store_true',
        help='Skip plot generation'
    )
    
    args = parser.parse_args()
    
    # Load or create config
    if args.config.endswith('.json'):
        with open(args.config) as f:
            config_dict = json.load(f)
            config = FilterConfig(**config_dict)
    else:
        config = FILTER_CONFIGS.get(
            args.config.lower(),
            FILTER_CONFIGS['default']
        )
    
    # Run analysis
    results = analyze_filter(
        config,
        output_dir=args.output_dir,
        plot=not args.no_plot
    )
    
    # Save results
    if args.output_dir:
        output_dir = Path(args.output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        results_path = output_dir / f"{config.name}_results.json"
        with open(results_path, 'w') as f:
            json.dump(results, f, indent=2)
        print(f"Saved results: {results_path}")


# Predefined filter configurations
FILTER_CONFIGS = {
    'default': FilterConfig(
        name='Standard Audio LPF',
        resistance_ohm=10e3,  # 10 kΩ
        capacitance_farad=1.6e-9,  # 1.6 nF
        description='fc ≈ 10 kHz, suitable for audio prefilter'
    ),
    'bass': FilterConfig(
        name='Bass Emphasis',
        resistance_ohm=47e3,  # 47 kΩ
        capacitance_farad=680e-12,  # 680 pF
        description='fc ≈ 5 kHz, emphasizes bass range'
    ),
    'midrange': FilterConfig(
        name='Midrange Focus',
        resistance_ohm=22e3,  # 22 kΩ
        capacitance_farad=330e-12,  # 330 pF
        description='fc ≈ 22 kHz, extended high-frequency'
    ),
    'treble': FilterConfig(
        name='Extended HF',
        resistance_ohm=4.7e3,  # 4.7 kΩ
        capacitance_farad=1e-9,  # 1 nF
        description='fc ≈ 34 kHz, for ultra-high-frequency'
    ),
}


if __name__ == '__main__':
    main()
