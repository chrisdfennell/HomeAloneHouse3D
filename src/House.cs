using Godot;
using System.Collections.Generic;
using System.Linq;

namespace ChristmasHouse;

/// <summary>Turns the Blender export into a place: collisions, doors, lamps, props, weather. Object names carry the meaning (see blender/build_house.py).</summary>
public partial class House : Node3D
{
    public class Door
    {
        public string Name;
        public Node3D Leaf;
        public StaticBody3D Body;
        public bool Open;
        public Vector3 Middle;
    }

    public readonly Dictionary<string, Vector3> Places = new();
    public readonly Dictionary<string, Node3D> Props = new();
    public readonly List<Door> Doors = new();
    public readonly List<Vector3> ChutePath = new();
    public readonly List<Vector3> ZipPath = new();
    public Node3D Hatch, Handlebar, SashL, SashR;
    readonly Dictionary<string, PackedScene> _pieces = new();
    readonly List<(OmniLight3D light, float energy, float seed)> _flicker = new();
    OmniLight3D _furnace;
    Vector3 _furnaceAt;
    float _furnaceEnergy;
    readonly List<(BaseMaterial3D mat, float phase)> _bulbs = new();
    readonly List<(string name, Node3D node)> _holders = new();
    readonly HashSet<string> _lit = new();
    readonly HashSet<ulong> _seenMats = new();
    readonly List<(OmniLight3D light, int floor)> _lamps = new();
    Node3D _train, _dancer, _pendulum;
    float _t;
    public bool MusicOn = true;

    /// <summary>Rooms, in game coordinates: box and the colour of the light that bounces around in it.</summary>
    static readonly (string name, int floor, Aabb box, string colour, float energy)[] Rooms = Json.ParseString(FileAccess.GetFileAsString("res://data/rooms.json")).AsGodotDictionary()["rooms"].AsGodotArray().Select(v =>
    {
        var r = v.AsGodotDictionary();
        var b = r["box"].AsFloat32Array();
        return (r["name"].AsString(), r["floor"].AsInt32(), Box(b[0], b[1], b[2], b[3], b[4], b[5]), r["color"].AsString(), r["energy"].AsSingle());
    }).ToArray();

    static Aabb Box(float x0, float x1, float y0, float y1, float z0, float z1) => new(new Vector3(x0, y0, z0), new Vector3(x1 - x0, y1 - y0, z1 - z0));

    /// <summary>The house as it came from Blender, piece by piece. The self test looks through it.</summary>
    public Node3D Model;
    public Node3D Train => _train;

    public static string RoomAt(Vector3 p) => Rooms.Where(r => r.box.Grow(.2f).HasPoint(p + Vector3.Up * .6f)).Select(r => r.name).FirstOrDefault() ?? "outside";

    public override void _Ready()
    {
        var model = GD.Load<PackedScene>("res://assets/house.glb").Instantiate<Node3D>();
        AddChild(model);
        Model = model;
        foreach (var n in model.GetChildren().OfType<Node3D>().OrderBy(c => c.Name.ToString(), System.StringComparer.Ordinal).ToList()) Sort(n);
        // Room for every lamp's shadow. When they don't fit, lamps push each other out and all of them are redrawn every frame.
        var view = GetTree().Root;
        view.PositionalShadowAtlasQuad0 = view.PositionalShadowAtlasQuad1 = view.PositionalShadowAtlasQuad2 = Viewport.PositionalShadowAtlasQuadrantSubdiv.Subdiv16;
        view.PositionalShadowAtlasQuad3 = Viewport.PositionalShadowAtlasQuadrantSubdiv.Subdiv64;
        PlaceProps();
        Firs();
        Static(model);
        Lamps();
        FrontLights();
        Weather();
        Sounds();
        _ = TakeProbePictures();
        foreach (var r in Rooms)
            AddChild(new ReflectionProbe
            {
                Position = r.box.GetCenter(), Size = r.box.Size + Vector3.One * .3f, Interior = true, BoxProjection = true, ReflectionMask = 1, CullMask = 0xFFFFF & ~4u, UpdateMode = ReflectionProbe.UpdateModeEnum.Once,
                AmbientMode = ReflectionProbe.AmbientModeEnum.Color, AmbientColor = new Color(r.colour), AmbientColorEnergy = r.energy, MaxDistance = 14, BlendDistance = .15f, Intensity = .7f,
                EnableShadows = true,          // off by default: then the lamps of other floors shine into the picture
            });
    }

    public bool Finished;          // the house has photographed itself, the curtain can go up

    /// <summary>The probes photograph their rooms once, one step a frame. Until they are done no lamp shows a highlight, and every lamp hangs lower:
    /// a glint on a doorknob or the burnt-out spot on the ceiling over a lamp is so bright that it would smear white over half the room.</summary>
    async System.Threading.Tasks.Task TakeProbePictures()
    {
        var all = GetChildren().OfType<Light3D>().Select(l => (l, l.LightSpecular, l.Position)).ToList();
        foreach (var (l, _, p) in all) { l.LightSpecular = 0; if (l is OmniLight3D && !_flicker.Any(f => f.light == l)) l.Position = p + Vector3.Down * .45f; }
        var vsync = DisplayServer.WindowGetVsyncMode();
        DisplayServer.WindowSetVsyncMode(DisplayServer.VSyncMode.Disabled);
        for (int i = 0; i < Rooms.Length * 8 + 16; i++) await ToSignal(GetTree(), SceneTree.SignalName.ProcessFrame);
        DisplayServer.WindowSetVsyncMode(vsync);
        foreach (var (l, s, p) in all) { l.LightSpecular = s; l.Position = p; }
        Finished = true;
    }

    static IEnumerable<MeshInstance3D> Meshes(Node n)
    {
        if (n is MeshInstance3D m) yield return m;
        foreach (var c in n.GetChildren()) foreach (var x in Meshes(c)) yield return x;
    }

    void Sort(Node3D n)
    {
        string name = n.Name;
        foreach (var m in Meshes(n)) Dress(m);
        if (name.StartsWith("Mark_") || name.StartsWith("Room_") || name.StartsWith("L_")) { Places[name] = n.GlobalPosition; return; }
        if (name.StartsWith("Path_")) { ChutePath.Add(n.GlobalPosition); return; }
        if (name.StartsWith("Door_")) { MakeDoor(n); return; }
        if (name.StartsWith("Zip_")) { ZipPath.Add(n.GlobalPosition); return; }
        if (name == "Hatch") { Hatch = n; return; }
        if (name == "Handlebar") { Handlebar = n; return; }
        if (name == "Switchlever") { Lever = n; return; }
        if (name == "SashL") { SashL = n; return; }
        if (name == "SashR") { SashR = n; return; }
        if (n is not MeshInstance3D mesh || name.Length < 2 || name[1] != '_') return;
        switch (name[0])
        {
            case 'M': { var walls = mesh.Mesh.CreateTrimeshShape(); walls.BackfaceCollision = true; Solid(mesh, walls); }; break;
            case 'X' or 'R': Solid(mesh, mesh.Mesh.CreateConvexShape(true, false)); mesh.Mesh = null; break;
            case 'B':
                var a = mesh.GetAabb();
                Solid(mesh, new BoxShape3D { Size = a.Size }, a.GetCenter());
                break;
        }
    }

    static StaticBody3D Solid(Node3D on, Shape3D shape, Vector3 at = default)
    {
        var b = new StaticBody3D { CollisionLayer = Usable.Solid, CollisionMask = 0 };
        b.AddChild(new CollisionShape3D { Shape = shape, Position = at });
        on.AddChild(b);
        return b;
    }

    /// <summary>Hands every surface its material from the library.</summary>
    void Dress(MeshInstance3D m)
    {
        if (m.Mesh == null) return;
        for (int i = 0; i < m.Mesh.GetSurfaceCount(); i++)
        {
            string n = m.Mesh.SurfaceGetMaterial(i)?.ResourceName ?? "";
            var mat = Look.Get(n);
            if (mat == null) continue;
            m.SetSurfaceOverrideMaterial(i, mat);
            if (n == "treebark") m.LodBias = 2.5f;
            if (n.StartsWith("bulb_") && mat is BaseMaterial3D b && _seenMats.Add(b.GetInstanceId())) _bulbs.Add((b, "rgbyw".IndexOf(n[5]) * 1.26f));
        }
        if (m.Name.ToString().Contains("Bulb")) m.CastShadow = GeometryInstance3D.ShadowCastingSetting.Off;
    }

    /// <summary>The bought-in pieces were made for a brighter exposure: lamps that glow less, darker fir.</summary>
    static void Tone(MeshInstance3D m)
    {
        for (int i = 0; i < m.Mesh.GetSurfaceCount(); i++)
        {
            if (m.Mesh.SurfaceGetMaterial(i) is not BaseMaterial3D b || b.HasMeta("toned")) continue;
            b.SetMeta("toned", true);
            float glow = b.ResourceName switch { "LampGlow" => .4f, "ShadeGlow" => .35f, "GlassFrost" => .3f, _ => 1 };
            if (glow < 1) b.EmissionEnergyMultiplier *= glow;
            if (b.ResourceName == "Needle") b.AlbedoColor = new Color(.62f, .74f, .60f);
            if (b.ResourceName == "Glass") b.Roughness = Mathf.Max(b.Roughness, .10f);
        }
    }

    /// <summary>The evergreens around the house: three firs from the pack, planted where blender/build_house.py wrote them down.</summary>
    void Firs()
    {
        if (!FileAccess.FileExists("res://data/trees.json") || !ResourceLoader.Exists("res://assets/props/ph_fir_sapling_medium_1.glb")) return;
        var made = new Dictionary<int, (Mesh mesh, Transform3D at, Material[] skin)>();
        foreach (var t in Json.ParseString(FileAccess.GetFileAsString("res://data/trees.json")).AsGodotArray())
        {
            var v = t.AsFloat32Array();
            int kind = (int)v[0] % 3 + 1;
            if (!made.TryGetValue(kind, out var fir))
            {
                var scene = GD.Load<PackedScene>($"res://assets/props/ph_fir_sapling_medium_{kind}.glb").Instantiate<Node3D>();
                var m = Meshes(scene).First();
                var at = Transform3D.Identity;
                for (Node3D n = m; n != null; n = n.GetParentOrNull<Node3D>()) at = n.Transform * at;
                var skin = Enumerable.Range(0, m.Mesh.GetSurfaceCount()).Select(i => m.Mesh.SurfaceGetMaterial(i) is BaseMaterial3D b
                    ? Look.Snowy(b.ResourceName, new Color(.80f, .88f, .82f), b.AlbedoTexture, b.NormalTexture, b.RoughnessTexture, b.Uv1Scale, b.Uv1Offset, .4f) : null).ToArray<Material>();
                made[kind] = fir = (m.Mesh, at, skin);
                scene.QueueFree();
            }
            bool far = Mathf.Abs(v[1]) > 24 || v[3] < -38 || v[3] > 26;
            var tree = new MeshInstance3D
            {
                Name = $"Fir_{_holders.Count}_{v[1]}", Mesh = fir.mesh, LodBias = far ? 1.2f : 3f, CastShadow = far ? GeometryInstance3D.ShadowCastingSetting.Off : GeometryInstance3D.ShadowCastingSetting.On,
                Transform = new Transform3D(Basis.FromEuler(new Vector3(0, Mathf.DegToRad(v[4]), 0)).Scaled(Vector3.One * v[5] * 1.15f), new Vector3(v[1], v[2], v[3])) * fir.at,
            };
            for (int i = 0; i < fir.skin.Length; i++) if (fir.skin[i] != null) tree.SetSurfaceOverrideMaterial(i, fir.skin[i]);
            AddChild(tree);
            if (far) continue;
            var fill = (MeshInstance3D)tree.Duplicate();              // the model is a lean young tree: two of them make a grown one
            fill.Transform = new Transform3D(tree.Basis.Rotated(Vector3.Up, 1.9f).Scaled(Vector3.One * .94f), tree.Position + Vector3.Up * .12f);
            AddChild(fill);
        }
    }

    static readonly string[] Moving = { "Screen", "Handset", "Cookie", "Train", "Dancer", "Pendulum", "Shade", "Bulb", "Hatch", "Door_", "Handlebar", "Sash", "Switchlever" };       // same list as blender/bake.py

    /// <summary>Everything that never moves is drawn from one mesh per room, with the bounced light baked by blender/bake.py.</summary>
    void Static(Node3D house)
    {
        if (!FileAccess.FileExists("res://data/static.json") || OS.GetCmdlineUserArgs().Contains("--loose")) return;
        var info = Json.ParseString(FileAccess.GetFileAsString("res://data/static.json")).AsGodotDictionary();
        var hidden = info["hidden"].AsStringArray().Select(x => x.Replace(".", "_")).ToHashSet();
        foreach (var m in Meshes(house)) if (hidden.Contains(m.Name)) m.Visible = false;
        foreach (var h in _holders)
            if (!h.name.StartsWith("ph_") && !h.name.StartsWith("kit_") && !h.name.StartsWith("christmas_tree") && !h.name.StartsWith("toy_train"))
                foreach (var m in Meshes(h.node)) if (!Moving.Any(x => m.Name.ToString().Replace("M_", "").Replace("N_", "").StartsWith(x))) m.Visible = false;
        var rooms = GD.Load<PackedScene>("res://assets/static.glb").Instantiate<Node3D>();
        AddChild(rooms);
        var lit = info["lightmaps"].AsGodotDictionary();
        foreach (var m in Meshes(rooms).ToList())
        {
            Dress(m);
            m.LodBias = 100;
            if (m.Name.ToString().StartsWith("Static_outside") || m.Name.ToString().StartsWith("Static_garage")) m.Layers = 2;      // the rooms' probes leave these alone
            string room = m.Name.ToString().Replace("Static_", "");
            if (room.EndsWith("_glow")) m.Layers = 4;          // no probe sees lamps and flames from a hand's breadth away and paints a wall with them
            if (room.EndsWith("_glow")) m.CastShadow = GeometryInstance3D.ShadowCastingSetting.Off;
            string file = $"res://data/light/{room}.bin.gz";
            if (!lit.ContainsKey(room) || !FileAccess.FileExists(file)) continue;
            using var z = new System.IO.Compression.GZipStream(new System.IO.MemoryStream(FileAccess.GetFileAsBytes(file)), System.IO.Compression.CompressionMode.Decompress);
            var raw = new System.IO.MemoryStream();
            z.CopyTo(raw);
            var bytes = raw.ToArray();
            int w = System.BitConverter.ToInt32(bytes, 0), t = System.BitConverter.ToInt32(bytes, 4);
            var img = Image.CreateFromData(w, t, false, Image.Format.Rgbah, bytes[8..]);
            img.Convert(Image.Format.Rgbe9995);
            var arr = new Texture2DArray();
            arr.CreateFromImages(new Godot.Collections.Array<Image> { img });
            var data = new LightmapGIData { LightmapTextures = new Godot.Collections.Array<TextureLayered> { arr } };
            var gi = new LightmapGI { Name = "Light_" + room };
            AddChild(gi);
            m.GIMode = GeometryInstance3D.GIModeEnum.Static;
            // Without bounds the engine takes it for a point at the origin, and the light goes out whenever that is out of view.
            RenderingServer.LightmapSetProbeBounds(data.GetRid(), m.GetAabb());
            data.AddUser(gi.GetPathTo(m), new Rect2(0, 0, 1, 1), 0, -1);
            gi.LightData = data;
            _lit.Add(room);
            GD.Print($"baked light: {room} {w}");
        }
    }

    void MakeDoor(Node3D leaf)
    {
        var box = Meshes(leaf).First().GetAabb();
        var size = new Vector3(box.Size.X, box.Size.Y, .07f);
        var mid = new Vector3(box.GetCenter().X, box.GetCenter().Y, 0);
        var d = new Door { Name = leaf.Name.ToString()[5..], Leaf = leaf, Body = Solid(leaf, new BoxShape3D { Size = size }, mid), Middle = leaf.ToGlobal(mid) };
        float shut = leaf.Rotation.Y;
        Tween tw = null;
        Usable.On(d.Body, () => d.Open ? "Close the door" : "Open the door", () =>
        {
            d.Open = !d.Open;
            var who = Main.I.Player.GlobalPosition;
            // Closed doors stop you, open ones never do, so a door can't trap anybody in a corner.
            float side = (d.Middle - who).Dot(leaf.GetParent<Node3D>().GlobalBasis * new Basis(Vector3.Up, shut) * Vector3.Back) < 0 ? 1 : -1;
            tw?.Kill();
            tw = CreateTween();
            if (d.Open) d.Body.CollisionLayer = Usable.UseLayer;
            tw.TweenProperty(leaf, "rotation:y", d.Open ? shut + side * Mathf.DegToRad(93) : shut, .75f).SetTrans(Tween.TransitionType.Sine).SetEase(Tween.EaseType.InOut);
            if (!d.Open) tw.TweenCallback(Callable.From(() => ShutWhenClear(d)));
            Sfx.Once(this, d.Open ? "door_open" : "door_close", d.Middle, -6);
        });
        Doors.Add(d);
    }

    void ShutWhenClear(Door d)
    {
        if (d.Open) return;
        var p = Main.I.Player.GlobalPosition;
        if (new Vector2(p.X - d.Middle.X, p.Z - d.Middle.Z).Length() < .75f && Mathf.Abs(p.Y + 1 - d.Middle.Y) < 1.5f) { GetTree().CreateTimer(.2).Timeout += () => ShutWhenClear(d); return; }
        d.Body.CollisionLayer = Usable.Solid | Usable.UseLayer;
    }

    void PlaceProps()
    {
        var data = Json.ParseString(FileAccess.GetFileAsString("res://data/props.json")).AsGodotDictionary()["props"].AsGodotArray();
        var solids = Json.ParseString(FileAccess.GetFileAsString("res://data/solids.json")).AsGodotDictionary();
        int k = 0;
        foreach (var v in data)
        {
            var p = v.AsGodotDictionary();
            string name = p["name"].AsString();
            var pos = p["pos"].AsGodotArray();
            var holder = new Node3D { Name = $"{name}_{k++}", Position = new Vector3(pos[0].AsSingle(), pos[1].AsSingle(), pos[2].AsSingle()), RotationDegrees = new Vector3(p.TryGetValue("rx", out var tip) ? tip.AsSingle() : 0, p["rot"].AsSingle(), 0), Scale = !p.TryGetValue("s", out var size) ? Vector3.One : size.VariantType == Variant.Type.Array ? new Vector3(size.AsFloat32Array()[0], size.AsFloat32Array()[1], size.AsFloat32Array()[2]) : Vector3.One * size.AsSingle() };
            AddChild(holder);
            if (!_pieces.TryGetValue(name, out var scene))
            {
                string path = $"res://assets/props/{name}.glb";
                _pieces[name] = scene = ResourceLoader.Exists(path) ? GD.Load<PackedScene>(path) : null;
            }
            string col = p["col"].AsString();
            Node3D piece;
            if (scene != null) piece = scene.Instantiate<Node3D>();
            else piece = new MeshInstance3D { Mesh = new BoxMesh { Size = new Vector3(.8f, .8f, .8f) }, Position = Vector3.Up * .4f }; // a plain box until the piece exists
            holder.AddChild(piece);
            _holders.Add((name, holder));
            if (!name.StartsWith("ph_") && !name.StartsWith("kit_")) foreach (var m in Meshes(piece)) Dress(m);
            else foreach (var m in Meshes(piece)) Tone(m);
            if (name == "kit_own_sink")         // blender/open_sink.py: the pack's cabinet with real bowls keeps the pack's paint
            {
                var from = GD.Load<PackedScene>("res://assets/props/kit_cabinet_sink.glb").Instantiate<Node3D>();
                foreach (var m in Meshes(piece)) for (int i = 0; i < m.Mesh.GetSurfaceCount(); i++) if (m.Mesh.SurfaceGetMaterial(i)?.ResourceName == "hero_cabinet_sink") m.SetSurfaceOverrideMaterial(i, Meshes(from).First().Mesh.SurfaceGetMaterial(0));
                from.QueueFree();
            }
            foreach (var m in Meshes(piece))
            {
                // Nobody sees a pencil from the street, and every small thing costs a draw in the shadow of every lamp.
                float big = m.GetAabb().GetLongestAxisSize() * holder.Scale.Y;
                if (big < .14f) m.CastShadow = GeometryInstance3D.ShadowCastingSetting.Off;
                if (big < 1.1f && !p.ContainsKey("id")) { m.VisibilityRangeEnd = big < .4f ? 8 : 13; m.VisibilityRangeEndMargin = 1; }
            }
            if (p.TryGetValue("id", out var id)) Props[id.AsString()] = holder;
            foreach (var c in piece.FindChildren("*", "CollisionObject3D", true, false)) c.QueueFree();
            if (col == "post") Solid(holder, new CylinderShape3D { Radius = .55f, Height = 2.4f }, Vector3.Up * 1.2f);
            else if (col != "none") Furniture(name, holder, solids);
        }
        Fill();
        if (Doors.Find(d => d.Name == "front") is { } front) foreach (var on in new[] { "knob", "wreath" }) if (Props.TryGetValue(on, out var thing)) thing.Reparent(front.Leaf);        // they turn with the door
        _train = Props.TryGetValue("train", out var t) ? t.FindChild("Train", true, false) as Node3D : null;
        foreach (var still in new[] { _train }) if (still != null) foreach (var m in Meshes(still)) m.CastShadow = GeometryInstance3D.ShadowCastingSetting.Off;
        _dancer = Props.TryGetValue("music", out var mu) ? mu.FindChild("Dancer", true, false) as Node3D : null;
        _pendulum = Props.TryGetValue("clock", out var cl) ? cl.FindChild("Pendulum", true, false) as Node3D : null;
        foreach (var small in new[] { _dancer, _pendulum }) if (small != null) foreach (var m in Meshes(small)) m.CastShadow = GeometryInstance3D.ShadowCastingSetting.Off;
    }

    /// <summary>Gaps behind furniture that one could drop into and not climb out of: invisible posts keep everybody out. The floor test finds them (tools/run.ps1 test -Only floor -Fill).</summary>
    void Fill()
    {
        var body = new StaticBody3D { Name = "Fills", CollisionLayer = Usable.Solid, CollisionMask = 0 };
        foreach (var v in Json.ParseString(FileAccess.GetFileAsString("res://data/fills.json")).AsGodotArray())
        {
            var a = v.AsGodotArray();
            body.AddChild(new CollisionShape3D { Shape = new BoxShape3D { Size = new Vector3(.125f, 2.1f, .125f) }, Position = new Vector3(a[0].AsSingle(), a[1].AsSingle() + 1.06f, a[2].AsSingle()) });
        }
        AddChild(body);
    }

    /// <summary>The boxes that blender/solids.py measured from the model. Nothing small on the floor ever stops anybody.</summary>
    static void Furniture(string name, Node3D holder, Godot.Collections.Dictionary solids)
    {
        if (!solids.TryGetValue(name, out var list)) { GD.PushError($"no solid shape for {name}: run blender/solids.py"); return; }
        var body = new StaticBody3D { CollisionLayer = Usable.Solid, CollisionMask = 0 };
        Aabb all = default;
        foreach (var v in list.AsGodotArray())
        {
            var b = v.AsGodotArray().Select(x => x.AsSingle()).ToArray();
            Vector3 at = new Vector3(b[0], b[1], b[2]) * holder.Scale, size = new Vector3(b[3], b[4], b[5]) * holder.Scale;
            body.AddChild(new CollisionShape3D { Shape = new BoxShape3D { Size = size }, Position = at });
            var a = new Aabb(at - size / 2, size);
            all = all.Size == Vector3.Zero ? a : all.Merge(a);
        }
        if (all.End.Y < .42f && Mathf.Min(all.Size.X, all.Size.Z) < .5f || all.End.Y < .7f && Mathf.Max(all.Size.X, all.Size.Z) < .34f) { body.Free(); return; }
        body.Name = "Solid";
        holder.AddChild(body);
        body.GlobalTransform = holder.GlobalTransform.Orthonormalized();
    }

    /// <summary>Lumens to light energy, shared with blender/bake.py.</summary>
    const float Lumen = .004f;

    /// <summary>The colour of a glowing body as a camera set to 3300 K sees it.</summary>
    static Color Kelvin(float k)
    {
        static Vector3 Raw(float k)
        {
            float t = k / 100, g = .39008f * Mathf.Log(t) - .63184f, b = t <= 19 ? 0 : .54321f * Mathf.Log(t - 10) - 1.19625f;
            static float P(float x) => Mathf.Pow(Mathf.Clamp(x, 0, 1), 2.2f);
            return new Vector3(1, P(g), P(b));
        }
        var c = Raw(k) / Raw(3300);
        c /= .2126f * c.X + .7152f * c.Y + .0722f * c.Z;
        c = c * .65f + Vector3.One * .35f;          // eyes and cameras adapt part of the way
        return new Color(c.X, c.Y, c.Z).LinearToSrgb();
    }

    void Lamps()
    {
        foreach (var v in Json.ParseString(FileAccess.GetFileAsString("res://data/lamps.json")).AsGodotDictionary()["lamps"].AsGodotArray())
        {
            var d = v.AsGodotDictionary();
            var at = d["pos"].AsGodotArray();
            if (d.ContainsKey("baked") && _lit.Contains(d["baked"].AsString())) continue;          // big soft sources live in the baked light
            bool shadow = d["shadow"].AsBool();
            float energy = d["lm"].AsSingle() * Lumen;
            var l = new OmniLight3D
            {
                Name = "Lamp_" + d["name"].AsString(), Position = new Vector3(at[0].AsSingle(), at[1].AsSingle(), at[2].AsSingle()), LightColor = d.TryGetValue("color", out var tint) ? new Color(tint.AsString()) : Kelvin(d["k"].AsSingle()), LightEnergy = energy, LightSpecular = d.ContainsKey("spec") ? d["spec"].AsSingle() : d.ContainsKey("flicker") ? .2f : .5f, OmniRange = d["range"].AsSingle(), OmniAttenuation = 2,
                ShadowEnabled = shadow, ShadowBias = .03f, ShadowNormalBias = 1f, ShadowBlur = 1, LightSize = d["size"].AsSingle(), OmniShadowMode = OmniLight3D.ShadowMode.Cube,
                DistanceFadeEnabled = true, DistanceFadeBegin = 34, DistanceFadeLength = 8, DistanceFadeShadow = 24, LightBakeMode = Light3D.BakeMode.Disabled,
            };
            AddChild(l);
            _lamps.Add((l, d["floor"].AsInt32()));
            if (d["name"].AsString() == "furnace") (_furnace, _furnaceAt, _furnaceEnergy) = (l, l.Position, energy);
            else if (d.ContainsKey("flicker")) _flicker.Add((l, energy, energy * 7));
        }
        // moonlight
        AddChild(new DirectionalLight3D { RotationDegrees = new Vector3(-38, -30, 0), LightColor = new Color("8fb0ff"), LightEnergy = .10f, ShadowEnabled = true, DirectionalShadowMaxDistance = 60, ShadowBias = .05f, ShadowNormalBias = 1.5f });
        // fire in the hearth
        if (Places.TryGetValue("Mark_Fire", out var f))
        {
            var mat = new ShaderMaterial { Shader = GD.Load<Shader>("res://shaders/flame.gdshader") };
            for (int i = 0; i < 5; i++)
            {
                var q = new MeshInstance3D { Mesh = new QuadMesh { Size = new Vector2(.32f, .50f - .07f * Mathf.Abs(i - 2)), CenterOffset = new Vector3(0, .22f, 0) }, MaterialOverride = mat, CastShadow = GeometryInstance3D.ShadowCastingSetting.Off };
                AddChild(q);
                q.GlobalPosition = f + new Vector3((i - 2) * .11f, 0, (i % 2) * .06f - .03f);
                q.SetInstanceShaderParameter("seed", i * 1.7f);
            }
        }
    }

    public Node3D Lever;
    public bool LightsOn = true;
    public int Bulbs;
    ShaderMaterial _strings;
    readonly List<(OmniLight3D light, float at)> _wash = new();
    float _run = 1.1f;
    /// <summary>All of them, from one end of the house to the other.</summary>
    public bool LightsRunning => LightsOn ? _run < 1.1f : _run > 0;

    /// <summary>The Christmas lights on the front: one mesh for every bulb, and a few soft lights for what they throw on brick and snow.</summary>
    void FrontLights()
    {
        var d = Json.ParseString(FileAccess.GetFileAsString("res://data/bulbs.json")).AsFloat32Array();
        _strings = new ShaderMaterial { Shader = GD.Load<Shader>("res://shaders/bulbs.gdshader") };
        Bulbs = d.Length / 4;
        var many = new MultiMesh { TransformFormat = MultiMesh.TransformFormatEnum.Transform3D, UseCustomData = true, Mesh = new SphereMesh { Radius = .013f, Height = .040f, RadialSegments = 8, Rings = 4, Material = _strings }, InstanceCount = Bulbs };
        var rng = new RandomNumberGenerator { Seed = 5 };
        for (int i = 0; i < Bulbs; i++)
        {
            many.SetInstanceTransform(i, new Transform3D(Basis.FromEuler(new Vector3(rng.RandfRange(-.5f, .5f), 0, rng.RandfRange(-.5f, .5f))), new Vector3(d[i * 4], d[i * 4 + 1], d[i * 4 + 2])));
            many.SetInstanceCustomData(i, new Color(d[i * 4 + 3], rng.Randf(), 0));
        }
        AddChild(new MultiMeshInstance3D { Name = "FrontBulbs", Multimesh = many, CastShadow = GeometryInstance3D.ShadowCastingSetting.Off, Layers = 4 });
        foreach (var (x, y, z, e, r) in new[] { (-8.6f, .9f, .4f, .55f, 4.5f), (-5.2f, .6f, 1.9f, .7f, 4.5f), (-2.7f, .6f, 1.9f, .7f, 4.5f), (2.7f, .6f, 1.9f, .7f, 4.5f), (5.2f, .6f, 1.9f, .7f, 4.5f), (8.6f, .9f, .4f, .55f, 4.5f),
            (-8.4f, 5.0f, .3f, .35f, 4.5f), (-4.2f, 5.2f, 1.2f, .35f, 5f), (0, 5.4f, 1.2f, .3f, 5f), (4.2f, 5.2f, 1.2f, .35f, 5f), (8.4f, 5.0f, .3f, .35f, 4.5f), (7.6f, 2.2f, 6.9f, .45f, 5f) })
        {
            var l = new OmniLight3D { Position = new Vector3(x, y, z), LightColor = new Color("ff9d52"), LightEnergy = e, OmniRange = r, OmniAttenuation = 1.2f, LightSpecular = .3f, LightCullMask = 2, ShadowEnabled = false, LightBakeMode = Light3D.BakeMode.Disabled };       // only what stands outside: they have no shadows
            l.SetMeta("e", e);
            AddChild(l);
            _wash.Add((l, (x + 11) / 22));
        }
        foreach (var n in Model.GetChildren().OfType<MeshInstance3D>()) if (new[] { "N_Lawn", "M_Lawn", "M_Paving", "N_Tree_right", "N_Trunk", "N_Shrub", "N_Snowskirt" }.Any(n.Name.ToString().StartsWith)) n.Layers |= 2;
        ShowLights();
    }

    void ShowLights()
    {
        _strings.SetShaderParameter("run", _run);
        foreach (var (l, at) in _wash) { float k = Mathf.Clamp((_run - at) * 8, 0, 1); l.Visible = k > 0; l.LightEnergy = l.GetMeta("e").AsSingle() * k; }
        if (Lever != null) Lever.Rotation = new Vector3(LightsOn ? 0 : .75f, 0, 0);
    }

    public void SwitchLights()
    {
        LightsOn = !LightsOn;
        if (LightsOn) _run = 0;
        Sfx.Once(this, "switch", Lever.GlobalPosition, -6);
        ShowLights();
    }

    Environment _env;

    /// <summary>Wet asphalt mirrors the lights: worth its price only outdoors.</summary>
    public void Outdoors(bool yes)
    {
        if (_env.SsrEnabled != yes) { _env.GlowIntensity = yes ? .5f : .3f; _env.SsrEnabled = yes; _env.SsrMaxSteps = 64; _env.SsrFadeIn = .1f; _env.SsrFadeOut = 1.5f; }
    }

    void Weather()
    {
        AddChild(new WorldEnvironment
        {
            Environment = _env = new Environment
            {
                BackgroundMode = Environment.BGMode.Sky, Sky = new Sky { SkyMaterial = new ShaderMaterial { Shader = GD.Load<Shader>("res://shaders/sky.gdshader") }, RadianceSize = Sky.RadianceSizeEnum.Size128, ProcessMode = Sky.ProcessModeEnum.Quality },
                AmbientLightSource = Environment.AmbientSource.Color, AmbientLightColor = new Color("6f8fd0"), AmbientLightEnergy = .12f,
                TonemapMode = Environment.ToneMapper.Agx, TonemapExposure = 1.4f, SsaoEnabled = true, SsaoIntensity = 1.6f, SsaoRadius = .35f, SsaoLightAffect = .15f, SsilEnabled = true, SsilIntensity = .4f,
                GlowEnabled = true, GlowIntensity = .30f, GlowBloom = 0, GlowHdrThreshold = 1.1f, GlowBlendMode = Environment.GlowBlendModeEnum.Screen,
                FogEnabled = true, FogMode = Environment.FogModeEnum.Depth, FogLightColor = new Color("2a3c66"), FogDepthBegin = 22, FogDepthEnd = 120, FogDensity = .85f, FogSkyAffect = 0,
                AdjustmentEnabled = true, AdjustmentSaturation = .96f, AdjustmentContrast = 1.07f,
            },
        });
        var flake = new QuadMesh { Size = Vector2.One * .035f, Material = new StandardMaterial3D { ShadingMode = BaseMaterial3D.ShadingModeEnum.Unshaded, AlbedoColor = new Color(.85f, .9f, 1, .8f), Transparency = BaseMaterial3D.TransparencyEnum.Alpha, BillboardMode = BaseMaterial3D.BillboardModeEnum.Particles, BillboardKeepScale = true, AlbedoTexture = Dot() } };
        // Four curtains of snow around the house, none of them over it: it never snows indoors.
        foreach (var (c, e) in new[] { (new Vector3(-2, 11, 15.4f), new Vector3(22, .5f, 13.6f)), (new Vector3(3.6f, 11, -27.5f), new Vector3(13.4f, .5f, 10.6f)), (new Vector3(-16.2f, 11, -7.4f), new Vector3(5.2f, .5f, 9f)), (new Vector3(-16, 11, -32), new Vector3(6, .5f, 6)), (new Vector3(15.6f, 11, -7.4f), new Vector3(4.4f, .5f, 9f)), (new Vector3(-4.6f, 11, -13.6f), new Vector3(5.6f, .5f, 3.1f)) })
        {
            AddChild(new GpuParticles3D
            {
                CastShadow = GeometryInstance3D.ShadowCastingSetting.Off, Position = c, Amount = (int)(e.X * e.Z * 7), Lifetime = 11, Preprocess = 11, VisibilityAabb = new Aabb(-e - Vector3.Up * 13, e * 2 + Vector3.Up * 15), DrawPass1 = flake, FixedFps = 0, Interpolate = false,
                ProcessMaterial = new ParticleProcessMaterial { EmissionShape = ParticleProcessMaterial.EmissionShapeEnum.Box, EmissionBoxExtents = e, Direction = Vector3.Down, Spread = 8, InitialVelocityMin = .9f, InitialVelocityMax = 1.4f, Gravity = Vector3.Zero, ScaleMin = .5f, ScaleMax = 1.3f, TurbulenceEnabled = true, TurbulenceNoiseStrength = .25f, TurbulenceNoiseScale = 3, TurbulenceInfluenceMin = .02f, TurbulenceInfluenceMax = .06f },
            });
        }
        if (Places.TryGetValue("Mark_Smoke", out var s))
        {
            var puff = new QuadMesh { Size = Vector2.One * 1.1f, Material = new StandardMaterial3D { ShadingMode = BaseMaterial3D.ShadingModeEnum.Unshaded, VertexColorUseAsAlbedo = true, AlbedoColor = new Color(.45f, .5f, .65f, .22f), Transparency = BaseMaterial3D.TransparencyEnum.Alpha, BillboardMode = BaseMaterial3D.BillboardModeEnum.Particles, BillboardKeepScale = true, AlbedoTexture = Dot() } };
            var curve = new Curve();
            curve.AddPoint(new Vector2(0, .3f));
            curve.AddPoint(new Vector2(1, 1));
            var fade = new Gradient { Offsets = new[] { 0f, .15f, 1f }, Colors = new[] { new Color(1, 1, 1, 0), Colors.White, new Color(1, 1, 1, 0) } };
            AddChild(new GpuParticles3D { CastShadow = GeometryInstance3D.ShadowCastingSetting.Off, Position = s, Amount = 26, Lifetime = 7, Preprocess = 7, DrawPass1 = puff, VisibilityAabb = new Aabb(new Vector3(-6, -1, -6), new Vector3(12, 12, 12)), ProcessMaterial = new ParticleProcessMaterial { Direction = Vector3.Up, Spread = 7, InitialVelocityMin = .7f, InitialVelocityMax = 1f, Gravity = new Vector3(.09f, .02f, 0), ScaleMin = 1.2f, ScaleMax = 2.4f, ScaleCurve = new CurveTexture { Curve = curve }, ColorRamp = new GradientTexture1D { Gradient = fade } } });
        }
    }

    static GradientTexture2D Dot() => new() { Width = 32, Height = 32, Fill = GradientTexture2D.FillEnum.Radial, FillFrom = new Vector2(.5f, .5f), FillTo = new Vector2(.5f, 0), Gradient = new Gradient { Offsets = new[] { 0f, .45f, 1f }, Colors = new[] { Colors.White, new Color(1, 1, 1, .6f), new Color(1, 1, 1, 0) } } };

    public AudioStreamPlayer3D Music;

    void Sounds()
    {
        Sfx.At(this, "fire_loop_mono", Places["Mark_Fire"], true, -4, 9, true);
        if (Props.TryGetValue("clock", out var c)) Sfx.At(this, "clock_loop_mono", c.GlobalPosition + Vector3.Up * 1.6f, true, -12, 8, true);
        if (Props.TryGetValue("music", out var m)) Music = Sfx.At(this, "music_house_mono", m.GlobalPosition + Vector3.Up * .2f, true, -12, 26, true);
    }

    public void ToggleMusic()
    {
        MusicOn = !MusicOn;
        Music.StreamPaused = !MusicOn;
        Sfx.Once(this, "switch", Music.GlobalPosition, -8);
    }

    public override void _Process(double delta)
    {
        float d = (float)delta;
        if (LightsRunning) { _run = Mathf.Clamp(_run + (LightsOn ? 1.1f : -6f) * d, 0, 1.1f); ShowLights(); }          // on: a second from end to end; off: all but at once
        _t += d;
        // Lamps of a floor nobody can see from here are off: from outside everything above ground shows, the stairwell joins the two main floors.
        var c = GetViewport().GetCamera3D().GlobalPosition;
        var here = Rooms.FirstOrDefault(r => r.box.Grow(.15f).HasPoint(c));
        int at = here.name is null or "garage" ? 9 : here.floor;
        foreach (var (l, f) in _lamps) l.Visible = f == 9 || (at == 9 ? f != -1 : f == at || (here.name is "hall" or "vestibule" or "living" or "dining" or "uphall" && f is 0 or 1) || (here.name is "breakfast" or "basement" && l.Name == "Lamp_basement_1") || (at == 0 && l.Name == "Lamp_stairwell"));
        Main.I.Player.Outside(at == 9);
        Outdoors(at == 9);
        if (_train != null) _train.RotateY(.42f * d);          // the engine is built facing this way round, cars behind it
        if (_dancer != null && MusicOn) _dancer.RotateY(1.1f * d);
        if (_pendulum != null) _pendulum.Rotation = new Vector3(0, 0, Mathf.Sin(_t * Mathf.Pi) * .10f);
        if (_furnace != null)               // it breathes: slow swells, the shadows of the bars crawl with it
        {
            float swell = .78f + .20f * Mathf.Sin(_t * .9f) + .12f * Mathf.Sin(_t * 3.7f + 1) + .07f * Mathf.Sin(_t * 6.1f);
            _furnace.LightEnergy = _furnaceEnergy * swell;
            _furnace.Position = _furnaceAt + new Vector3(.05f * Mathf.Sin(_t * 2.3f), .05f * Mathf.Sin(_t * 3.1f + 2), 0);
        }
        foreach (var (l, e, s) in _flicker) l.LightEnergy = e * (.88f + .07f * Mathf.Sin(_t * 5.1f + s) + .05f * Mathf.Sin(_t * 8.3f + s * 2));
        foreach (var (b, p) in _bulbs) b.EmissionEnergyMultiplier = 5f + 2.4f * Mathf.Sin(_t * .9f + p);     // a slow swell, never a flash
    }
}
