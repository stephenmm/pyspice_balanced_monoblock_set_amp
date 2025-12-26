"""
Unit tests for RC low-pass filter analysis module.

Run with: pytest tests/ -v
"""

import pytest
import numpy as np
from pathlib import Path
import tempfile

from filter_analysis import (
    FilterConfig,
    create_filter_circuit,
    run_ac_analysis,
    calculate_filter_metrics,
)


class TestFilterConfig:
    """Test FilterConfig data class and calculations."""

    def test_cutoff_frequency_calculation(self):
        """Test theoretical cutoff frequency calculation."""
        # fc = 1/(2πRC)
        config = FilterConfig(
            name="Test",
            resistance_ohm=10e3,  # 10 kΩ
            capacitance_farad=1.6e-9  # 1.6 nF
        )
        
        # Expected: fc = 1 / (2π * 10e3 * 1.6e-9) ≈ 9.95 kHz
        expected_fc = 1 / (2 * np.pi * 10e3 * 1.6e-9)
        assert abs(config.cutoff_frequency_hz - expected_fc) < 1.0
        assert 9900 < config.cutoff_frequency_hz < 10100  # Roughly 10 kHz

    def test_config_to_dict(self):
        """Test conversion to dictionary."""
        config = FilterConfig(
            name="Test Filter",
            resistance_ohm=1e3,
            capacitance_farad=100e-9
        )
        
        config_dict = config.to_dict()
        
        assert config_dict['name'] == "Test Filter"
        assert config_dict['resistance_ohm'] == 1e3
        assert config_dict['capacitance_farad'] == 100e-9
        assert 'cutoff_frequency_hz' in config_dict
        assert isinstance(config_dict['cutoff_frequency_hz'], float)

    def test_predefined_configs_exist(self):
        """Test that predefined filter configurations are valid."""
        from filter_analysis import FILTER_CONFIGS
        
        required_configs = ['default', 'bass', 'midrange', 'treble']
        for config_name in required_configs:
            assert config_name in FILTER_CONFIGS
            config = FILTER_CONFIGS[config_name]
            assert isinstance(config, FilterConfig)
            assert config.cutoff_frequency_hz > 0


class TestCircuitCreation:
    """Test PySpice circuit creation."""

    def test_circuit_created(self):
        """Test that circuit can be created without error."""
        config = FilterConfig(
            name="Test",
            resistance_ohm=10e3,
            capacitance_farad=1.6e-9
        )
        
        circuit = create_filter_circuit(config)
        
        assert circuit is not None
        assert "RC Low-Pass Filter" in str(circuit)

    def test_circuit_nodes_present(self):
        """Test that circuit has expected nodes."""
        config = FilterConfig(
            name="Test",
            resistance_ohm=10e3,
            capacitance_farad=1.6e-9
        )
        
        circuit = create_filter_circuit(config)
        circuit_str = str(circuit)
        
        # Check expected node names appear
        assert 'input' in circuit_str
        assert 'output' in circuit_str
        # SPICE netlist uses '0' for ground, not 'gnd'
        assert ' 0 ' in circuit_str or '0\n' in circuit_str


class TestACAnalysis:
    """Test AC frequency response analysis."""

    def test_ac_analysis_runs(self):
        """Test that AC analysis completes without error."""
        config = FilterConfig(
            name="Test",
            resistance_ohm=10e3,
            capacitance_farad=1.6e-9
        )
        
        circuit = create_filter_circuit(config)
        frequencies, magnitude_db, phase_deg = run_ac_analysis(circuit)
        
        assert len(frequencies) > 0
        assert len(magnitude_db) > 0
        assert len(phase_deg) > 0
        assert len(frequencies) == len(magnitude_db) == len(phase_deg)

    def test_frequency_logarithmic_spacing(self):
        """Test that frequencies are logarithmically spaced."""
        config = FilterConfig(
            name="Test",
            resistance_ohm=10e3,
            capacitance_farad=1.6e-9
        )
        
        circuit = create_filter_circuit(config)
        frequencies, _, _ = run_ac_analysis(circuit)
        
        # Frequencies should start around 10 Hz and go to 40 kHz
        assert frequencies[0] >= 9
        assert frequencies[-1] >= 35e3
        
        # Check logarithmic spacing (ratio between consecutive points should be consistent)
        ratios = frequencies[1:] / frequencies[:-1]
        mean_ratio = np.mean(ratios)
        assert 1.0 < mean_ratio < 1.3  # Typical for decade logarithmic spacing

    def test_magnitude_decreases_with_frequency(self):
        """Test that low-pass filter attenuates high frequencies."""
        config = FilterConfig(
            name="Test",
            resistance_ohm=10e3,
            capacitance_farad=1.6e-9
        )
        
        circuit = create_filter_circuit(config)
        _, magnitude_db, _ = run_ac_analysis(circuit)
        
        # Magnitude at low frequency should be higher than at high frequency
        # (typical -20 dB/decade rolloff for RC filter)
        assert magnitude_db[0] > magnitude_db[-1] + 10
        # At least 10 dB difference between DC and 40 kHz

    def test_phase_rolloff(self):
        """Test that phase rolls off as expected."""
        config = FilterConfig(
            name="Test",
            resistance_ohm=10e3,
            capacitance_farad=1.6e-9
        )
        
        circuit = create_filter_circuit(config)
        _, _, phase_deg = run_ac_analysis(circuit)
        
        # Phase should go from ~0° (low freq) to ~-90° (high freq) for 1st order filter
        assert phase_deg[0] > -45  # Near 0° at low freq
        assert phase_deg[-1] < -45  # Near -90° at high freq


class TestFilterMetrics:
    """Test filter metric calculations."""

    def test_metrics_calculated(self):
        """Test that metrics can be calculated without error."""
        config = FilterConfig(
            name="Test",
            resistance_ohm=10e3,
            capacitance_farad=1.6e-9
        )
        
        circuit = create_filter_circuit(config)
        frequencies, magnitude_db, _ = run_ac_analysis(circuit)
        
        metrics = calculate_filter_metrics(frequencies, magnitude_db, config)
        
        assert 'dc_gain_db' in metrics
        assert 'measured_cutoff_hz' in metrics
        assert 'theoretical_cutoff_hz' in metrics
        assert 'cutoff_error_percent' in metrics
        assert 'gain_at_40khz_db' in metrics
        assert 'rolloff_db_decade' in metrics

    def test_cutoff_frequency_reasonable(self):
        """Test that measured cutoff is close to theoretical."""
        config = FilterConfig(
            name="Test",
            resistance_ohm=10e3,
            capacitance_farad=1.6e-9
        )
        
        circuit = create_filter_circuit(config)
        frequencies, magnitude_db, _ = run_ac_analysis(circuit)
        metrics = calculate_filter_metrics(frequencies, magnitude_db, config)
        
        # Measured should be within 10% of theoretical
        error = metrics['cutoff_error_percent']
        assert error < 10, f"Cutoff error {error}% exceeds 10%"

    def test_rolloff_rate(self):
        """Test that rolloff is calculated and negative."""
        config = FilterConfig(
            name="Test",
            resistance_ohm=10e3,
            capacitance_farad=1.6e-9
        )
        
        circuit = create_filter_circuit(config)
        frequencies, magnitude_db, _ = run_ac_analysis(circuit)
        metrics = calculate_filter_metrics(frequencies, magnitude_db, config)
        
        rolloff = metrics['rolloff_db_decade']
        # Rolloff should be negative (filter attenuates high frequencies)
        assert rolloff < 0, f"Rolloff {rolloff} should be negative"
        # Magnitude should decrease with frequency
        assert magnitude_db[0] > magnitude_db[-1], "Low freq gain should exceed high freq gain"


class TestConfigurationVariations:
    """Test analysis across different filter configurations."""

    @pytest.mark.parametrize("config_name", ["default", "bass", "midrange", "treble"])
    def test_all_predefined_configs(self, config_name):
        """Test that all predefined configurations work."""
        from filter_analysis import FILTER_CONFIGS
        
        config = FILTER_CONFIGS[config_name]
        circuit = create_filter_circuit(config)
        frequencies, magnitude_db, phase_deg = run_ac_analysis(circuit)
        
        assert len(frequencies) > 0
        assert len(magnitude_db) > 0
        assert len(phase_deg) > 0
        
        metrics = calculate_filter_metrics(frequencies, magnitude_db, config)
        assert metrics['cutoff_error_percent'] < 15  # Allow some tolerance


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
