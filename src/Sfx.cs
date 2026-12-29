using Godot;
using System.Collections.Generic;

namespace ChristmasHouse;

/// <summary>The house's sounds: res://audio/house/name.wav. A missing file is silence, never an error.</summary>
public static class Sfx
{
    static readonly Dictionary<string, AudioStream> Cache = new();

    public static AudioStream Get(string name, bool loop = false)
    {
        string path = name.Contains('/') ? $"res://audio/{name}.wav" : $"res://audio/house/{name}.wav";
        if (Cache.TryGetValue(path, out var s)) return s;
        s = ResourceLoader.Exists(path) ? GD.Load<AudioStream>(path) : null;
        if (loop && s is AudioStreamWav w) { w.LoopMode = AudioStreamWav.LoopModeEnum.Forward; w.LoopBegin = 0; w.LoopEnd = (int)(w.GetLength() * w.MixRate); }
        return Cache[path] = s;
    }

    public static AudioStreamPlayer Flat(Node parent, string name, bool loop = false, float db = 0, bool play = false)
    {
        var p = new AudioStreamPlayer { Stream = Get(name, loop), VolumeDb = db, Autoplay = play };
        parent.AddChild(p);
        return p;
    }

    public static AudioStreamPlayer3D At(Node3D parent, string name, Vector3 at, bool loop = false, float db = 0, float reach = 9, bool play = false)
    {
        var p = new AudioStreamPlayer3D { Stream = Get(name, loop), VolumeDb = db, MaxDistance = reach, UnitSize = 2.2f, Autoplay = play, AttenuationFilterCutoffHz = 6000 };
        parent.AddChild(p);
        p.Position = at;
        return p;
    }

    public static void Once(Node3D parent, string name, Vector3 at, float db = 0, float pitch = 1)
    {
        if (Get(name) == null) return;
        var p = At(parent, name, at, false, db, 16);
        p.PitchScale = pitch;
        p.Finished += p.QueueFree;
        p.Play();
    }
}
