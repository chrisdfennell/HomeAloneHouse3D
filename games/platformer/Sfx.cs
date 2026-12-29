using System.Collections.Generic;
using Godot;

namespace TvPlatformer;

/// <summary>Plays res://audio/platformer/&lt;name&gt;.wav by name; a missing file is silence.</summary>
public partial class Sfx : Node
{
    const string Dir = "res://audio/platformer/";
    readonly Dictionary<string, AudioStream> cache = new();
    readonly AudioStreamPlayer[] voices = new AudioStreamPlayer[8];
    AudioStreamPlayer music;
    string song = "";
    float songLevel = 1;
    int next;
    public float Volume = 1;
    public string Bus = "Master";
    public bool Quiet;
    public readonly Dictionary<string, int> Asked = new();   // what was asked for, for the tests

    public override void _Ready()
    {
        for (int i = 0; i < voices.Length; i++) AddChild(voices[i] = new AudioStreamPlayer { Bus = Bus });
        AddChild(music = new AudioStreamPlayer { Bus = Bus });
    }

    AudioStream Get(string name)
    {
        if (cache.TryGetValue(name, out var s)) return s;
        string path = Dir + name + ".wav";
        s = ResourceLoader.Exists(path) ? GD.Load<AudioStream>(path) : null;
        if (s is AudioStreamWav w && name.StartsWith("music") && w.LoopMode == AudioStreamWav.LoopModeEnum.Disabled)
        {
            w.LoopMode = AudioStreamWav.LoopModeEnum.Forward;
            w.LoopEnd = (int)(w.GetLength() * w.MixRate);
        }
        return cache[name] = s;
    }

    public void Play(string name, float pitch = 1, float level = 1)
    {
        if (Quiet) return;
        Asked[name] = Asked.GetValueOrDefault(name) + 1;
        var s = Get(name);
        if (s == null) return;
        var p = voices[next++ % voices.Length];
        p.Stream = s; p.PitchScale = pitch; p.VolumeDb = Mathf.LinearToDb(Mathf.Max(0.0001f, level * Volume));
        p.Play();
    }

    public void Music(string name, float level = 0.6f)
    {
        songLevel = level;
        if (name == song) return;
        song = name;
        music.Stop();
        music.Stream = name == "" ? null : Get(name);
        if (music.Stream != null) music.Play();
    }

    public override void _Process(double delta)
    {
        if (music.Stream == null) return;
        float want = Mathf.LinearToDb(Mathf.Max(0.0001f, songLevel * Volume));
        music.VolumeDb = Mathf.MoveToward(music.VolumeDb, want, 40 * (float)delta);
    }
}
