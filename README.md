# RIFF-MIDS-to-SMF
RIFF - MIDS to SMF

# RIFF MIDS to Standard MIDI Converter

A zero-dependency Python command-line tool that converts legacy **RIFF MIDS** (MIDI Stream) audio files into **Standard MIDI Format 0** (`.mid`).

## Features
* Parses `RIFF` / `MIDS` binary headers, `fmt ` time division, and `data` event buffers.
* Supports short MIDI messages (`MEVT_SHORTMSG`), tempo changes (`MEVT_TEMPO`), delay padding (`MEVT_NOP`), and SysEx events (`MEVT_F_LONG`).
* Built purely with Python's standard library (`struct`, `sys`, `pathlib`).

## Requirements
* Python 3.10 or higher.

## Usage
Run the script from your terminal or command prompt:

```bash
python convert_to_rrct.py <path_to_source_file.mids>
```

The converted file will be saved in the same directory as the source file under the name `RRCT.mid`.

## Author
**Nam Phương Đông**

## License
This project is released into the public domain under **The Unlicense**. See the [LICENSE](LICENSE) file for details.
