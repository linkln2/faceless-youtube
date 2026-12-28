"""Write a list of timed events (seconds) to a type-0 MIDI file at fixed 120 BPM (1 tick = 1/1920 s)."""
import mido

TPB = 960
TEMPO = 500000  # 120 BPM -> 1920 ticks per second
TICKS_PER_SEC = TPB * 1_000_000 / TEMPO


def write_midi(path, notes, ccs=(), bend=0, keyswitch=None, end_time=None):
    """notes: (on_s, off_s, pitch, vel); ccs: (time_s, cc, value). Pitch bend and keyswitch are sent at t=0."""
    ev = []  # (tick, order, msg)
    ev.append((0, 0, mido.Message("pitchwheel", pitch=int(bend), channel=0)))
    ev.append((0, 0, mido.Message("control_change", control=64, value=0, channel=0)))
    if keyswitch is not None:
        ev.append((0, 1, mido.Message("note_on", note=keyswitch, velocity=1, channel=0)))
        ev.append((10, 1, mido.Message("note_off", note=keyswitch, velocity=0, channel=0)))
    # Same-tick order: note-offs, then controllers (in given order), then note-ons.
    for t, cc, v in ccs:
        ev.append((round(t * TICKS_PER_SEC), 2, mido.Message("control_change", control=cc, value=int(v), channel=0)))
    for on, off, p, v in notes:
        ev.append((round(on * TICKS_PER_SEC), 4, mido.Message("note_on", note=int(p), velocity=int(v), channel=0)))
        ev.append((round(off * TICKS_PER_SEC), 1, mido.Message("note_off", note=int(p), velocity=0, channel=0)))
    if end_time is not None:  # dummy event so the renderer keeps going through the release tail
        ev.append((round(end_time * TICKS_PER_SEC), 9, mido.Message("control_change", control=110, value=0, channel=0)))
    ev.sort(key=lambda e: (e[0], e[1]))
    mid = mido.MidiFile(type=0, ticks_per_beat=TPB)
    tr = mido.MidiTrack()
    mid.tracks.append(tr)
    tr.append(mido.MetaMessage("set_tempo", tempo=TEMPO, time=0))
    last = 0
    for tick, _, msg in ev:
        tr.append(msg.copy(time=tick - last))
        last = tick
    tr.append(mido.MetaMessage("end_of_track", time=0))
    mid.save(str(path))
