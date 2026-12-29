using Godot;
using System;
using System.Collections.Generic;

namespace ChristmasHouse;

/// <summary>Something the player can use with E: a body on the use layer plus what it says and does.</summary>
public class Usable
{
    public const uint Solid = 1, UseLayer = 2;
    static readonly Dictionary<ulong, Usable> All = new();
    public static IEnumerable<Usable> Everything => All.Values;
    public Func<string> Label;
    public Action Do;
    public Node3D Body;

    public static Usable On(CollisionObject3D body, Func<string> label, Action act)
    {
        body.CollisionLayer |= UseLayer;
        return All[body.GetInstanceId()] = new Usable { Label = label, Do = act, Body = body };
    }

    /// <summary>An invisible box around a small thing.</summary>
    public static Usable Box(Node3D parent, Vector3 centre, Vector3 size, Func<string> label, Action act)
    {
        var a = new Area3D { CollisionLayer = 0, CollisionMask = 0, Monitoring = false };
        a.AddChild(new CollisionShape3D { Shape = new BoxShape3D { Size = size } });
        parent.AddChild(a);
        a.Position = centre;
        return On(a, label, act);
    }

    public static Usable Of(GodotObject o) => o != null && All.TryGetValue(o.GetInstanceId(), out var u) ? u : null;
}
