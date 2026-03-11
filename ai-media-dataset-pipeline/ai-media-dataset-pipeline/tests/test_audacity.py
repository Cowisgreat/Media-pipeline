"""Tests for Audacity macro and scripting generation."""

import tempfile
from pathlib import Path

import pytest

from src.audio.audacity_macros import (
    generate_audacity_assets,
    generate_batch_script,
    generate_macro_script,
    generate_pipe_commands,
)


class TestMacroGeneration:
    def test_basic_macro(self):
        macro = generate_macro_script(
            effects_chain=["Normalize", "Compressor", "Limiter"],
            export_format="WAV",
            macro_name="test_macro",
        )
        assert "Normalize" in macro
        assert "Compressor" in macro
        assert "Limiter" in macro
        assert "ExportWav:" in macro
        assert "test_macro" in macro

    def test_macro_mp3_export(self):
        macro = generate_macro_script(
            effects_chain=["Normalize"],
            export_format="MP3",
        )
        assert "ExportMp3:" in macro

    def test_macro_with_inline_params(self):
        macro = generate_macro_script(
            effects_chain=["Compressor:Threshold=-12 Ratio=2.0"],
        )
        assert "Compressor:Threshold=-12 Ratio=2.0" in macro

    def test_macro_with_dict_effects(self):
        macro = generate_macro_script(
            effects_chain=[
                {"name": "Compressor", "params": {"Threshold": -18, "Ratio": 4.0}},
            ],
        )
        assert "Compressor:" in macro
        assert "Threshold" in macro


class TestPipeCommands:
    def test_basic_pipe_commands(self):
        cmds = generate_pipe_commands(
            input_file="input.wav",
            output_file="output.wav",
            effects_chain=["Normalize", "Compressor"],
        )
        assert 'Import2: Filename="input.wav"' in cmds
        assert "Select: Track=0" in cmds
        assert 'Export2: Filename="output.wav"' in cmds
        assert "Normalize" in cmds

    def test_pipe_cleanup(self):
        cmds = generate_pipe_commands("in.wav", "out.wav", ["Normalize"])
        assert "RemoveTracks:" in cmds


class TestBatchScript:
    def test_basic_batch_script(self):
        script = generate_batch_script()
        assert "#!/bin/bash" in script
        assert "audacity" in script.lower() or "batch" in script.lower()
        assert "*.wav" in script

    def test_custom_dirs(self):
        script = generate_batch_script(
            input_dir="/custom/input",
            output_dir="/custom/output",
        )
        assert "/custom/input" in script
        assert "/custom/output" in script


class TestAudacityAssets:
    def test_generate_assets(self):
        config = {
            "generate_macros": True,
            "macro_export_format": "WAV",
            "macro_effects_chain": ["Normalize", "Limiter"],
            "pipe_commands": True,
            "batch_script": True,
        }

        with tempfile.TemporaryDirectory() as tmpdir:
            result = generate_audacity_assets(
                config=config,
                output_dir=Path(tmpdir),
                sample_ids=["audio_0001", "audio_0002"],
            )

            assert len(result["macros"]) >= 1
            assert len(result["pipe_commands"]) == 2
            assert len(result["scripts"]) == 1

            # Verify files exist
            for path in result["macros"]:
                assert Path(path).exists()
            for path in result["pipe_commands"]:
                assert Path(path).exists()

    def test_disabled_generation(self):
        config = {"generate_macros": False}
        with tempfile.TemporaryDirectory() as tmpdir:
            result = generate_audacity_assets(config, Path(tmpdir))
            assert all(len(v) == 0 for v in result.values())
