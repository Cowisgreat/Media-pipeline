# Tools Integration Guide

This guide explains how to use the generated assets with each supported open-source tool.

## Audacity

### Installing Macros

1. Open Audacity
2. Go to **Tools → Macros**
3. Click **Import** and select the generated `.txt` macro files from `output/audacity/macros/`
4. The macros will appear in the Macros list

### Using mod-script-pipe

The mod-script-pipe interface allows programmatic control of a running Audacity instance.

**Setup:**
1. Open Audacity
2. Go to **Edit → Preferences → Modules**
3. Enable `mod-script-pipe` and restart Audacity
4. The named pipes will be created at:
   - Linux/macOS: `/tmp/audacity_script_pipe.to` and `/tmp/audacity_script_pipe.from`
   - Windows: `\\.\pipe\ToSrvPipe` and `\\.\pipe\FromSrvPipe`

**Usage:**
```bash
# Send a pipe command file
cat output/audacity/pipe_commands/audio_0001.txt > /tmp/audacity_script_pipe.to

# Read response
cat /tmp/audacity_script_pipe.from
```

### Batch Processing

The generated `batch_process.sh` script automates processing of all generated WAV files:

```bash
# Make executable
chmod +x output/audacity/batch_process.sh

# Run with defaults
./output/audacity/batch_process.sh

# Custom directories
./output/audacity/batch_process.sh /path/to/input /path/to/output
```

## LMMS

### Opening Generated Projects

1. Open LMMS
2. Go to **Project → Open** and select a `.mmp` file from `output/lmms/`
3. The project will load with preconfigured instruments and note patterns
4. Press Play to preview, or export via **File → Export**

### Rendering via CLI

LMMS supports headless rendering:

```bash
lmms render output/lmms/project_001.mmp \
  --output output/rendered/project_001.wav \
  --format wav \
  --samplerate 44100 \
  --bitrate 192
```

### Batch Rendering

```bash
for f in output/lmms/*.mmp; do
    basename=$(basename "$f" .mmp)
    lmms render "$f" --output "output/rendered/${basename}.wav" --format wav
done
```

## Ardour

### Opening Sessions

1. Open Ardour
2. Go to **Session → Open** and navigate to `output/ardour/session_001/`
3. Select the `.ardour` session file
4. The session loads with track routing and gain staging preconfigured

### Audio Pool

Generated WAV files should be copied or symlinked into the session's interchange directory:

```bash
# Link audio files into the Ardour session pool
ln -s $(pwd)/output/audio/*.wav output/ardour/session_001/interchange/session_001/audiofiles/
```

### Exporting

In Ardour:
1. Set the export range (Session → Properties → Set session range)
2. Go to **Session → Export → Export to Audio File**
3. Choose format and destination

## Shotcut / OpenShot (MLT)

### Opening in Shotcut

1. Open Shotcut
2. Go to **File → Open MLT XML as Clip** or **File → Open File**
3. Select an `.mlt` file from `output/video/`
4. The composition loads with all scenes, transitions, and overlays

### Rendering via melt CLI

The `melt` command-line tool (shipped with Shotcut) can render MLT compositions:

```bash
# Render to MP4
melt output/video/video_0001.mlt \
  -consumer avformat:output/rendered/video_0001.mp4 \
  vcodec=libx264 crf=18 acodec=aac

# Render to ProRes
melt output/video/video_0001.mlt \
  -consumer avformat:output/rendered/video_0001.mov \
  vcodec=prores_ks profile=3

# Batch render all compositions
for f in output/video/*.mlt; do
    basename=$(basename "$f" .mlt)
    melt "$f" -consumer avformat:"output/rendered/${basename}.mp4" vcodec=libx264 crf=18
done
```

### OpenShot

OpenShot can import MLT XML files:
1. Open OpenShot
2. Go to **File → Import Project**
3. Select the `.mlt` file
4. Adjust timeline as needed and export

## FFmpeg

FFmpeg is used as a utility for format conversion and final encoding:

```bash
# Convert WAV to FLAC
ffmpeg -i output/audio/audio_0001.wav output/audio/audio_0001.flac

# Batch convert to MP3
for f in output/audio/*.wav; do
    ffmpeg -i "$f" -codec:a libmp3lame -qscale:a 2 "${f%.wav}.mp3"
done

# Render MLT to video (alternative to melt)
ffmpeg -f lavfi -i "color=c=black:s=1920x1080:d=10" -vf "drawtext=text='AI Training Sample':fontsize=72:fontcolor=white:x=(w-text_w)/2:y=(h-text_h)/2" output.mp4
```
