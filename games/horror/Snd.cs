using System.Collections.Generic;
using Godot;

namespace BasementHorror;

/// <summary>Plays res://audio/horror/&lt;name&gt;.wav by name; a sound that is not there is simply silent.</summary>
public partial class Snd : Node
{
    readonly Dictionary<string, AudioStream> _streams = new();
    readonly Dictionary<string, AudioStreamPlayer> _loops = new();
    readonly AudioStreamPlayer[] _flat = new AudioStreamPlayer[8];
    readonly AudioStreamPlayer3D[] _spot = new AudioStreamPlayer3D[8];
    readonly Dictionary<string, float> _want = new();
    int _f, _s;

    public override void _Ready()
    {
        for (int i = 0; i < 8; i++)
        {
            AddChild(_flat[i] = new AudioStreamPlayer());
            AddChild(_spot[i] = new AudioStreamPlayer3D { UnitSize = 5, MaxDistance = 45 });
        }
    }

    AudioStream Get(string name)
    {
        if (_streams.TryGetValue(name, out var s)) return s;
        string path = $"res://audio/horror/{name}.wav";
        return _streams[name] = ResourceLoader.Exists(path) ? GD.Load<AudioStream>(path) : null;
    }

    public void Play(string name, float db = 0, float pitch = 1)
    {
        if (Get(name) is not { } s) return;
        var p = _flat[_f++ % 8]; p.Stream = s; p.VolumeDb = db; p.PitchScale = pitch; p.Play();
    }

    public void PlayAt(string name, Vector3 at, float db = 0, float pitch = 1)
    {
        if (Get(name) is not { } s) return;
        var p = _spot[_s++ % 8]; p.Stream = s; p.GlobalPosition = at; p.VolumeDb = db; p.PitchScale = pitch; p.Play();
    }

    /// Loops while its level is above 0; levels glide. Started again at its end, so the file needs no loop points.
    public void Loop(string name, float level) => _want[name] = level;

    public void Quiet()
    {
        foreach (var k in new List<string>(_want.Keys)) _want[k] = 0;
        foreach (var p in _flat) p.Stop();
        foreach (var p in _spot) p.Stop();
    }

    public override void _Process(double delta)
    {
        foreach (var (name, level) in _want)
        {
            if (Get(name) is not { } s) continue;
            if (!_loops.TryGetValue(name, out var p)) { if (level <= 0) continue; AddChild(p = _loops[name] = new AudioStreamPlayer { Stream = s, VolumeLinear = 0 }); }
            p.VolumeLinear = Mathf.MoveToward(p.VolumeLinear, level, (float)delta * .8f);
            if (p.VolumeLinear > .001f && !p.Playing) p.Play();
            else if (p.VolumeLinear <= .001f && p.Playing) p.Stop();
        }
    }
}
