"""Mono copies of the stereo loops that are placed in the 3D world. python tools/mono.py"""
import array, os, wave

d = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'audio', 'house')
for n in ('fire_loop', 'clock_loop', 'music_house'):
    with wave.open(os.path.join(d, n + '.wav')) as w:
        a = array.array('h', w.readframes(w.getnframes()))
        rate = w.getframerate()
        assert w.getnchannels() == 2 and w.getsampwidth() == 2
    m = array.array('h', ((a[i] + a[i + 1]) // 2 for i in range(0, len(a), 2)))
    with wave.open(os.path.join(d, n + '_mono.wav'), 'wb') as w:
        w.setnchannels(1), w.setsampwidth(2), w.setframerate(rate)
        w.writeframes(m.tobytes())
