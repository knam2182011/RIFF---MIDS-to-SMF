# Author: Nam Phương Đông - knam2182011
# License: The Unlicense (Public Domain)

import struct
import sys
from pathlib import Path

def write_vlq(val: int) -> bytes:
    """Convert an integer into MIDI Variable-Length Quantity (VLQ) format."""
    if val == 0:
        return b'\x00'
    chunks = []
    while val > 0:
        chunks.append(val & 0x7F)
        val >>= 7
    chunks.reverse()
    out = bytearray()
    for i in range(len(chunks) - 1):
        out.append(chunks[i] | 0x80)
    out.append(chunks[-1])
    return bytes(out)

def convert_mids_to_rrct(input_path: str | Path, output_name: str = "RRCT.mid") -> None:
    src = Path(input_path)
    data = src.read_bytes()

    # Validate RIFF and MIDS headers
    if len(data) < 12 or data[0:4] != b'RIFF' or data[8:12] != b'MIDS':
        raise ValueError(f"File '{src.name}' does not contain a valid RIFF ... MIDS header.")

    pos = 12
    time_division = 480  # Default ticks per quarter note
    midi_events = bytearray()

    while pos + 8 <= len(data):
        chunk_id = data[pos:pos+4]
        chunk_size = struct.unpack('<I', data[pos+4:pos+8])[0]
        chunk_data = data[pos+8 : pos+8+chunk_size]

        if chunk_id == b'fmt ':
            # Read Time Division (ticks per quarter note)
            if len(chunk_data) >= 4:
                time_division = struct.unpack('<I', chunk_data[0:4])[0]

        elif chunk_id == b'data':
            # Skip the first 4 bytes (buffer count) and iterate through event buffers
            d_pos = 4
            while d_pos + 8 <= len(chunk_data):
                buf_size = struct.unpack('<I', chunk_data[d_pos+4 : d_pos+8])[0]
                buf_end = d_pos + 8 + buf_size
                ev_pos = d_pos + 8

                while ev_pos + 12 <= buf_end:
                    dw_delta, dw_stream_id, dw_event = struct.unpack('<III', chunk_data[ev_pos : ev_pos+12])
                    ev_pos += 12

                    ev_type = (dw_event >> 24) & 0xFF
                    ev_param = dw_event & 0x00FFFFFF

                    if ev_type & 0x80:  # Long event (MEVT_F_LONG)
                        padded_len = (ev_param + 3) & ~3
                        payload = chunk_data[ev_pos : ev_pos + ev_param]
                        ev_pos += padded_len

                        if (ev_type & 0x7F) == 0x01:  # SysEx event
                            midi_events.extend(write_vlq(dw_delta))
                            if payload.startswith(b'\xF0'):
                                midi_events.append(0xF0)
                                midi_events.extend(write_vlq(len(payload) - 1))
                                midi_events.extend(payload[1:])
                            else:
                                midi_events.append(0xF7)
                                midi_events.extend(write_vlq(len(payload)))
                                midi_events.extend(payload)
                    else:  # Short event
                        if ev_type == 0x00:  # MEVT_SHORTMSG (Note, CC, Program Change, etc.)
                            status = ev_param & 0xFF
                            d1 = (ev_param >> 8) & 0xFF
                            d2 = (ev_param >> 16) & 0xFF
                            cmd = status & 0xF0

                            midi_events.extend(write_vlq(dw_delta))
                            if cmd in (0xC0, 0xD0):
                                midi_events.extend(bytes([status, d1]))
                            else:
                                midi_events.extend(bytes([status, d1, d2]))

                        elif ev_type == 0x01:  # MEVT_TEMPO
                            midi_events.extend(write_vlq(dw_delta))
                            midi_events.extend(b'\xFF\x51\x03')
                            midi_events.extend(ev_param.to_bytes(3, 'big'))

                        elif ev_type == 0x02 and dw_delta > 0:  # MEVT_NOP (preserve delay timing)
                            midi_events.extend(write_vlq(dw_delta))
                            midi_events.extend(b'\xFF\x01\x00')

                d_pos = buf_end + (buf_end % 2)

        pos += 8 + chunk_size + (chunk_size % 2)

    # Standard End of Track meta event
    midi_events.extend(b'\x00\xFF\x2F\x00')

    # Pack into Standard MIDI Format 0 (SMF0)
    mthd = struct.pack('>4sIHHH', b'MThd', 6, 0, 1, time_division)
    mtrk = struct.pack('>4sI', b'MTrk', len(midi_events)) + midi_events

    out_path = src.parent / output_name
    out_path.write_bytes(mthd + mtrk)
    print(f"Success! Exported Standard MIDI file to: {out_path}")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python convert_to_rrct.py <source_file_path>")
        sys.exit(1)

    convert_mids_to_rrct(sys.argv[1], "RRCT.mid")
