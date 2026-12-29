using Godot;
using System;
using System.Collections.Generic;
using System.Linq;
using System.Threading.Tasks;

namespace ChristmasHouse;

/// <summary>Plays the house with real key presses. --test: floods the walkable ground, then walks the whole evening. --shots: only takes pictures.
/// Pictures go to shots/. Exit code 0 when every check passed.</summary>
public partial class SelfTest : Node
{
    const float Cell = .125f;           // fine enough to find the middle of a narrow door
    int _failed;
    string _dir;
    House H => Main.I.House;
    Player P => Main.I.Player;

    // walkable ground, as a graph
    readonly List<Vector3> _pos = new();
    readonly List<List<int>> _next = new();
    readonly Dictionary<(int, int, int), int> _at = new();

    [System.Runtime.InteropServices.DllImport("user32.dll", EntryPoint = "SetWindowLongPtrW")] static extern IntPtr SetStyle(IntPtr w, int which, IntPtr value);
    [System.Runtime.InteropServices.DllImport("user32.dll", EntryPoint = "GetWindowLongPtrW")] static extern IntPtr GetStyle(IntPtr w, int which);

    /// <summary>A test never shows up on anybody's screen: no taskbar button, no focus, far outside every monitor, and back there at once if something moves it.</summary>
    void StayAway()
    {
        var w = GetWindow();
        if (w.Mode != Window.ModeEnum.Windowed) w.Mode = Window.ModeEnum.Windowed;
        if (w.Position != Far) w.Position = Far;
        if (w.Size != Small) w.Size = Small;
    }

    static readonly Vector2I Far = new(9000, 4000), Small = OS.GetCmdlineUserArgs().Contains("--wide") ? new(5120, 1440) : new(1600, 900);

    public override void _Process(double delta) => StayAway();

    public override async void _Ready()
    {
        ProcessPhysicsPriority = -100;          // the television player acts before the game moves
        GetWindow().Unfocusable = true;
        if (OS.GetName() == "Windows")
        {
            var h = (IntPtr)DisplayServer.WindowGetNativeHandle(DisplayServer.HandleType.WindowHandle);
            SetStyle(h, -20, (IntPtr)((GetStyle(h, -20).ToInt64() & ~0x40000L) | 0x80 | 0x08000000));      // tool window, never activated
        }
        StayAway();
        ProcessMode = ProcessModeEnum.Always;
        _dir = ProjectSettings.GlobalizePath("res://shots");
        DirAccess.MakeDirRecursiveAbsolute(_dir);
        try
        {
            Check(await Until(() => H.Finished, 40), "the house is ready");
            await Frames(20);
            if (OS.GetCmdlineUserArgs().Contains("--shots")) await Shots();
            else
            {
                NothingFromOutside();
                if (!OS.GetCmdlineUserArgs().Contains("--only=rooms")) await Evening();
            }
        }
        catch (Exception e) { Check(false, "ran to the end: " + e); }
        GD.Print(_failed == 0 ? "SELFTEST PASSED" : $"SELFTEST FAILED: {_failed}");
        await Frames(2);
        GetTree().Quit(_failed == 0 ? 0 : 1);
    }

    void Check(bool ok, string what)
    {
        GD.Print((ok ? "ok    " : "FAIL  ") + what);
        if (!ok) _failed++;
    }

    async Task Frames(int n) { for (int i = 0; i < n; i++) await ToSignal(GetTree(), SceneTree.SignalName.PhysicsFrame); }

    async Task<bool> Until(Func<bool> f, float seconds)
    {
        for (int i = 0; i < seconds * 60; i++) { if (f()) return true; await Frames(1); }
        return f();
    }

    async Task Shot(string name)
    {
        await Frames(8);
        await ToSignal(RenderingServer.Singleton, RenderingServer.SignalName.FramePostDraw);
        GetViewport().GetTexture().GetImage().SavePng($"{_dir}/{name}.png");
    }

    // ------------------------------------------------------------ pictures
    async Task Shots()
    {
        var views = new (string, Vector3, Vector3)[]
        {
            ("door", new(0.12f, 1.7f, -0.95f), new(-0.35f, 2.15f, -8.2f)),
            ("landing", new(0.35f, 4.04f, -8.1f), new(-0.05f, 0.9f, 0f)),
            ("hall", new(1.2f, 1.7f, -2.0f), new(-1.0f, 1.7f, -8f)),
            ("hall_right", new(-1.0f, 1.7f, -2.0f), new(1.8f, 1.3f, -6.2f)),
            ("stairfoot", new(0.75f, 1.35f, -2.2f), new(-0.7f, 0.55f, -4.4f)),
            ("line", new(9.6f, 1.7f, -2.6f), new(-10f, 1.5f, -2.6f)),
            ("line2", new(5.9f, 1.7f, -2.6f), new(-10f, 1.5f, -2.6f)),
            ("gallery", new(1.1f, 4.76f, -4.6f), new(-1.2f, 3.6f, -8.6f)),
            ("uphall", new(6.0f, 4.76f, -3.5f), new(-6f, 4.3f, -3.5f)),
            ("backhall", new(3.3f, 4.76f, -6.0f), new(2.5f, 3.6f, -11f)),
            ("living", new(-2.3f, 1.7f, -2.4f), new(-5.2f, 1.0f, -8.4f)),
            ("living2", new(-2.6f, 1.7f, -8f), new(-6f, 1f, 0f)),
            ("den", new(-7.1f, 1.7f, -2.2f), new(-8.9f, 1f, -7.6f)),
            ("dining", new(2.4f, 1.7f, -0.8f), new(5f, 1f, -5.9f)),
            ("sunroom", new(6.9f, 1.7f, -6.8f), new(9.4f, 1f, -1f)),
            ("breakfast", new(5.9f, 1.7f, -6.6f), new(2.6f, 1.2f, -11f)),
            ("kitchen", new(5.0f, 1.7f, -8.2f), new(8.6f, 1f, -14.5f)),
            ("powder", new(1.45f, 1.7f, -9.75f), new(-1.6f, .9f, -9.1f)),
            ("brother", new(-2.3f, 4.76f, -0.8f), new(-9f, 3.8f, -2.8f)),
            ("bath", new(1.4f, 4.76f, -2.5f), new(-1.2f, 3.4f, -0.4f)),
            ("boys", new(2.2f, 4.76f, -2.5f), new(6f, 3.6f, -0.6f)),
            ("parents", new(6.9f, 4.76f, -1.4f), new(9.6f, 3.6f, -4.5f)),
            ("parentsbath", new(9.8f, 4.76f, -7.4f), new(7f, 3.7f, -5.8f)),
            ("parentsbath_door", new(8.7f, 4.95f, -5.5f), new(8.75f, 3.0f, -6.9f)),      // from beside the door, across the tub, toilet and counter
            ("girlsright", new(4.2f, 4.76f, -4.6f), new(5.8f, 3.6f, -8.4f)),
            ("girlsleft", new(-3.4f, 4.76f, -5.5f), new(-4.8f, 3.7f, -8.4f)),
            ("train_1", new(-5.3f, 1.5f, -5.2f), new(-5.4f, .05f, -6.35f)),
            ("train_2", new(-5.3f, 1.5f, -5.2f), new(-5.4f, .05f, -6.35f)),
            ("attic", new(4.0f, 7.81f, -3.0f), new(-3f, 7.2f, -6.2f)),
            ("attic2", new(-4.2f, 7.81f, -6.2f), new(3.5f, 7f, -2.4f)),
            ("attic_window", new(-1.9f, 7.81f, -6.0f), new(-3f, 5.5f, -20f)),
            ("basement", new(3.3f, -0.85f, -10.6f), new(6f, -1.6f, -3f)),
            ("basement2", new(9.4f, -0.85f, -3.6f), new(4f, -1.5f, -9f)),
            ("computer", new(8.0f, -0.95f, -6.2f), new(9.8f, -1.6f, -7.4f)),
            ("front", new(-1.6f, 1.15f, 19.4f), new(-0.6f, 2.9f, 0f)),
            ("lights", new(-1.6f, 1.15f, 19.4f), new(-0.4f, 3.0f, 0f)),
            ("lights_off", new(-1.6f, 1.15f, 19.4f), new(-0.4f, 3.0f, 0f)),
            ("lights_near", new(-3.4f, 1.15f, 8.4f), new(-4.4f, 2.2f, 0f)),
            ("fire", new(-3.4f, 1.3f, -6.2f), new(-4.3f, .6f, -8.6f)),
            ("frontdoor", new(.3f, 1.3f, 3.6f), new(0f, 1.3f, 0f)),
            ("path", new(-4.6f, 1.15f, 9.6f), new(-0.6f, 0.8f, 0f)),
            ("switch", new(0.5f, 1.7f, -1.15f), new(1.2f, 1.25f, 0f)),
            ("photo", new(-9.5f, 1.15f, 20f), new(0f, 3.0f, 0f)),
            ("elevation", new(0f, 3.2f, 24f), new(0f, 3.4f, 0f)),
            ("porch", new(-2.2f, 1.2f, 7.2f), new(0f, 1.6f, 0f)),
            ("driveway", new(-14.4f, 1.15f, -3f), new(-14.0f, 1.5f, -17f)),
            ("fridge", new(7.7f, 1.6f, -8.55f), new(9.4f, 1.15f, -8.5f)),
            ("sink", new(0.65f, 4.70f, -1.35f), new(1.45f, 3.95f, -1.12f)),
            ("sink2", new(8.95f, 1.75f, -11.0f), new(9.9f, .85f, -11.16f)),
            ("mail", new(7.6f, 1.55f, -9.7f), new(8.3f, .9f, -10.6f)),
            ("floor_toys", new(4.0f, 4.4f, -.9f), new(4.0f, 3.1f, -2.0f)),
            ("yard_firs", new(-8f, 1.2f, -20f), new(-19f, 3f, -31f)),
            ("trunk", new(-4.0f, 1.0f, 14.6f), new(-5.6f, 1.0f, 11.5f)),
            ("garage2", new(-14.35f, 1.15f, -17.6f), new(-14.4f, 0.4f, -24f)),
            ("landing2", new(0.0f, 4.76f, -4.6f), new(-0.3f, 3.9f, -8.6f)),
            ("garage", new(-14.35f, 1.15f, -15.6f), new(-14.4f, 0.6f, -22f)),
            ("back", new(3f, 1.15f, -26f), new(-1f, 3.4f, -8f)),
            ("back2", new(-12f, 2f, -27f), new(2f, 3f, -10f)),
            ("treehouse", new(-1.0f, 1.4f, -22f), new(-4.4f, 3.4f, -31f)),
            ("treetop", new(-4.4f, 4.45f, -31.0f), new(-1.5f, 5.5f, -8f)),
            ("steps", new(8.6f, 1.15f, -19.6f), new(8.65f, -1.4f, -15.6f)),
            ("roof", new(-14f, 14f, 20f), new(0f, 5f, -4f)),
            ("roofback", new(12f, 14f, -26f), new(0f, 5f, -6f)),
        };
        P.Frozen = true;
        foreach (var d in H.Doors.Where(d => d.Name is not ("front" or "kitchen_back" or "garage"))) { d.Leaf.RotateY(1.45f); d.Open = true; };
        var only = OS.GetCmdlineUserArgs().FirstOrDefault(a => a.StartsWith("--only="))?[7..].Split(',');
        await Frames(170);
        Main.I.Hud.Hush();
        Main.I.Hud.Layer = 0;
        Main.I.Seated = true;
        foreach (var (n, eye, to) in views)
        {
            if (only != null && !only.Contains(n)) continue;
            P.GlobalPosition = eye - Vector3.Up * Player.Eye;
            P.Cam.GlobalTransform = new Transform3D(Basis.Identity, eye).LookingAt(to, Vector3.Up);
            if (n == "lights_off" == H.LightsOn) H.SwitchLights();
            if (n == "train_1") H.Train.Rotation = new Vector3(0, -2.1f, 0);         // the near side of the tree, coming from the left
            await Frames(45);
            await Shot("view_" + n);
            GD.Print($"{n}: {Performance.GetMonitor(Performance.Monitor.RenderTotalDrawCallsInFrame)} draws ({RenderingServer.GetRenderingInfo(RenderingServer.RenderingInfo.TotalPrimitivesInFrame)} triangles, visible {RenderingServer.ViewportGetRenderInfo(GetViewport().GetViewportRid(), RenderingServer.ViewportRenderInfoType.Visible, RenderingServer.ViewportRenderInfo.DrawCallsInFrame)}, shadows {RenderingServer.ViewportGetRenderInfo(GetViewport().GetViewportRid(), RenderingServer.ViewportRenderInfoType.Shadow, RenderingServer.ViewportRenderInfo.DrawCallsInFrame)}), gpu {RenderingServer.ViewportGetMeasuredRenderTimeGpu(GetViewport().GetViewportRid()):0.0} ms");
            RenderingServer.ViewportSetMeasureRenderTime(GetViewport().GetViewportRid(), true);
            if (OS.GetCmdlineUserArgs().Contains("--flicker")) await Flicker(n);
            if (OS.GetCmdlineUserArgs().Contains("--wide")) await Speed(n);
        }
        if (OS.GetCmdlineUserArgs().Contains("--why")) await Why();
    }

    /// <summary>The camera creeps sideways, 3 mm a frame; whatever jumps bright-dark-bright meanwhile flickers. Writes how much, and a picture with the spots in red.</summary>
    async Task Flicker(string n)
    {
        const int Shots = 12;
        var at = P.Cam.GlobalTransform;
        var seen = new List<byte[]>();
        Image last = null;
        for (int i = 0; i < Shots; i++)
        {
            P.Cam.GlobalTransform = new Transform3D(at.Basis, at.Origin + at.Basis.X * .003f * (i + 1));
            await ToSignal(RenderingServer.Singleton, RenderingServer.SignalName.FramePostDraw);
            last = GetViewport().GetTexture().GetImage();
            var grey = (Image)last.Duplicate();
            grey.Convert(Image.Format.L8);
            seen.Add(grey.GetData());
            await Frames(1);
        }
        P.Cam.GlobalTransform = at;
        int w = last.GetWidth(), bad = 0;
        last.Convert(Image.Format.Rgb8);
        var rgb = last.GetData();
        for (int p = 0; p < seen[0].Length; p++)
        {
            int turns = 0;
            for (int i = 1; i + 1 < Shots; i++)
            {
                int a = seen[i][p] - seen[i - 1][p], b = seen[i + 1][p] - seen[i][p];
                if (a * b < 0 && Math.Abs(a) > 14 && Math.Abs(b) > 14) turns++;
            }
            if (turns < 3) continue;
            bad++;
            rgb[p * 3] = 255; rgb[p * 3 + 1] = rgb[p * 3 + 2] = 0;
        }
        Image.CreateFromData(w, last.GetHeight(), false, Image.Format.Rgb8, rgb).SavePng($"{_dir}/flicker_{n}.png");
        GD.Print($"  {n}: {100f * bad / seen[0].Length:0.000} % of the picture flickers");
    }

    /// <summary>How long a frame takes without waiting for the screen, and how much memory the pictures take.</summary>
    async Task Speed(string n)
    {
        DisplayServer.WindowSetVsyncMode(DisplayServer.VSyncMode.Disabled);
        Engine.MaxFps = 0;
        var at = P.Cam.GlobalTransform;
        await Frames(20);
        double gpu = 0;
        var clock = System.Diagnostics.Stopwatch.StartNew();
        for (int i = 0; i < 90; i++)
        {
            P.Cam.GlobalTransform = new Transform3D(at.Basis.Rotated(Vector3.Up, Mathf.Sin(i * .07f) * .15f), at.Origin);
            await ToSignal(RenderingServer.Singleton, RenderingServer.SignalName.FramePostDraw);
            gpu += RenderingServer.ViewportGetMeasuredRenderTimeGpu(GetViewport().GetViewportRid());
        }
        double all = clock.Elapsed.TotalMilliseconds / 90;
        P.Cam.GlobalTransform = at;
        GD.Print($"  {n} at {GetViewport().GetVisibleRect().Size}: {1000 / all:0} fps ({all:0.0} ms a frame, graphics card {gpu / 90:0.0} ms), textures {RenderingServer.GetRenderingInfo(RenderingServer.RenderingInfo.TextureMemUsed) / 1e9:0.00} GB, all video memory {RenderingServer.GetRenderingInfo(RenderingServer.RenderingInfo.VideoMemUsed) / 1e9:0.00} GB");
    }

    /// <summary>Which lights redraw their shadows every frame, and what each costs.</summary>
    async Task Why()
    {
        long Shadows() => (long)RenderingServer.ViewportGetRenderInfo(GetViewport().GetViewportRid(), RenderingServer.ViewportRenderInfoType.Shadow, RenderingServer.ViewportRenderInfo.DrawCallsInFrame);
        async Task Try(string what, Action act) { long a = Shadows(); act(); await Frames(12); GD.Print($"  {what}: {a} -> {Shadows()} shadow draws"); }
        await Try("nothing", () => { });
        await Try("house asleep", () => H.ProcessMode = ProcessModeEnum.Disabled);
        await Try("no interpolation", () => GetTree().PhysicsInterpolation = false);
        await Try("no particles", () => { foreach (var p in H.GetChildren().OfType<GpuParticles3D>()) p.Visible = false; });
        await Try("no screens", () => { foreach (var s in new[] { Main.I.Tv, Main.I.Pc }) { s.ProcessMode = ProcessModeEnum.Disabled; s.View.RenderTargetUpdateMode = SubViewport.UpdateMode.Disabled; } });
        await Try("no tree", () => { foreach (var c in H.GetChildren().OfType<Node3D>().Where(c => c.Name.ToString().Contains("tree"))) c.Visible = false; });
        foreach (var l in H.GetChildren().OfType<Light3D>().Where(l => l.ShadowEnabled))
        {
            long a = Shadows();
            l.ShadowEnabled = false;
            await Frames(6);
            GD.Print($"  {l.Name}: {a - Shadows()} shadow draws a frame");
        }
    }

    // ------------------------------------------------------------ what belongs outside stays outside
    static readonly string[] OutsideThings = { "Roof", "Chimney", "Porch", "Hood", "Column", "Pilaster", "Front_rails", "Areaway", "Arearail", "Far", "Tree", "Bigtree", "Trunk", "Shrub", "Lawn", "Paving", "Snowskirt",
        "Hills", "Neighbours", "Lamppost", "Zipline", "Netting", "Garage" };
    static readonly string[] OutsideStuff = { "shingle", "snow", "brick", "limestone", "shutter", "asphalt" };
    static readonly string[] IndoorStone = { "Fireplace", "Mantel", "Fire_logs", "Furnace", "Kitchen", "Bathrooms" };

    /// <summary>No roof, chimney, brick, snow or tree may reach into the space of a room, on any floor. The attic ends at its own slopes.</summary>
    void NothingFromOutside()
    {
        const float skin = .03f;
        var meshes = H.Model.GetChildren().OfType<MeshInstance3D>().Concat(H.Model.FindChildren("*", "MeshInstance3D", true, false).OfType<MeshInstance3D>()).Distinct().ToList();
        int rooms = 0, looked = 0;
        foreach (var v in Json.ParseString(FileAccess.GetFileAsString("res://data/rooms.json")).AsGodotDictionary()["rooms"].AsGodotArray())
        {
            var r = v.AsGodotDictionary();
            var b = r["box"].AsFloat32Array();
            var walls = new List<Plane> { new(Vector3.Right, b[1] - skin), new(Vector3.Left, -b[0] - skin), new(Vector3.Up, b[3] - skin), new(Vector3.Down, -b[2] - skin), new(Vector3.Back, b[5] - skin), new(Vector3.Forward, -b[4] - skin) };
            if (r.ContainsKey("slopes"))
            {
                var s = r["slopes"].AsFloat32Array();
                Plane Slope(Vector3 outward, float reach) { var n = new Vector3(outward.X * s[1], 1, outward.Z * s[1]); return new Plane(n.Normalized(), (s[0] + s[1] * reach) / n.Length() - skin); }
                walls.AddRange(new[] { Slope(Vector3.Back, 0), Slope(Vector3.Forward, s[2]), Slope(Vector3.Right, s[3]), Slope(Vector3.Left, s[3]) });
            }
            var space = new Aabb(new Vector3(b[0], b[2], b[4]), new Vector3(b[1] - b[0], b[3] - b[2], b[5] - b[4]));
            var found = new Dictionary<string, (float area, Vector3 at)>();
            foreach (var m in meshes)
            {
                string name = m.Name.ToString(), thing = name.Length > 2 && name[1] == '_' ? name[2..] : name;
                if (name[0] is 'X' or 'R' || !(m.GlobalTransform * m.GetAabb()).Intersects(space)) continue;
                bool ours = OutsideThings.Any(thing.StartsWith) && !(r["name"].AsString() == "garage" && thing.StartsWith("Garage"));
                if (r["name"].AsString() == "garage" && !ours) continue;
                for (int i = 0; i < m.Mesh.GetSurfaceCount(); i++)
                {
                    string stuff = (m.Mesh.SurfaceGetMaterial(i) ?? m.GetActiveMaterial(i))?.ResourceName ?? "";
                    if (!ours && !(OutsideStuff.Contains(stuff) && !IndoorStone.Any(thing.StartsWith))) continue;
                    looked++;
                    var a = m.Mesh.SurfaceGetArrays(i);
                    var p = a[(int)Mesh.ArrayType.Vertex].AsVector3Array();
                    var idx = a[(int)Mesh.ArrayType.Index].AsInt32Array();
                    for (int t = 0; t + 2 < idx.Length; t += 3)
                    {
                        var poly = new List<Vector3> { m.GlobalTransform * p[idx[t]], m.GlobalTransform * p[idx[t + 1]], m.GlobalTransform * p[idx[t + 2]] };
                        foreach (var w in walls)
                        {
                            var kept = new List<Vector3>();
                            for (int k = 0; k < poly.Count; k++)
                            {
                                Vector3 c = poly[k], d = poly[(k + 1) % poly.Count];
                                float x = w.DistanceTo(c), y = w.DistanceTo(d);
                                if (x <= 0) kept.Add(c);
                                if (x * y < 0) kept.Add(c.Lerp(d, x / (x - y)));
                            }
                            poly = kept;
                            if (poly.Count < 3) break;
                        }
                        if (poly.Count < 3) continue;
                        var sum = Vector3.Zero;
                        for (int k = 1; k + 1 < poly.Count; k++) sum += (poly[k] - poly[0]).Cross(poly[k + 1] - poly[0]);
                        string key = $"{thing} ({stuff})";
                        found.TryGetValue(key, out var old);
                        found[key] = (old.area + sum.Length() / 2, poly[0]);
                    }
                }
            }
            rooms++;
            foreach (var (k, f) in found.Where(f => f.Value.area > .0005f)) Check(false, $"{r["label"].AsString()} [{r["name"].AsString()}]: {k} reaches {f.area:0.000} m2 into the room, at {f.at}");
        }
        Check(looked > 20, $"looked for pieces of the outside in {rooms} rooms");
    }

    // ------------------------------------------------------------ walkable ground
    enum By { Walk, Low, Hop, Leap }          // upright; bent or on hands and knees; a jump onto something next to you; a flight over a gap
    readonly List<List<(int to, By how)>> _ways = new();
    readonly List<bool> _tall = new();

    bool Free(Vector3 feet, float tall, float lift)
    {
        _cap.Radius = Player.Radius;
        _cap.Height = Mathf.Max(tall - .1f, .54f);
        _probe.Shape = _cap;
        _probe.Transform = new Transform3D(Basis.Identity, feet + Vector3.Up * (_cap.Height / 2 + lift));
        return P.GetWorld3D().DirectSpaceState.IntersectShape(_probe, 1).Count == 0;
    }

    readonly CapsuleShape3D _cap = new();
    readonly PhysicsShapeQueryParameters3D _probe = new() { CollisionMask = Usable.Solid };

    /// <summary>The place to stand in a cell of the grid, looking down from this height. 0: nothing, else 1 + its number.</summary>
    int Place(int x, int z, float from, float most = 99)
    {
        var space = P.GetWorld3D().DirectSpaceState;
        foreach (float off in new[] { 0, .035f, -.035f })          // a grid point right on the rounded edge of a slab or in a crack: look just beside it
        {
            float px = x * Cell + off, pz = z * Cell + off;
            var hit = space.IntersectRay(PhysicsRayQueryParameters3D.Create(new Vector3(px, from, pz), new Vector3(px, from - 9, pz), Usable.Solid));
            if (hit.Count == 0) continue;
            float up = hit["normal"].AsVector3().Y;
            if (up < .6f) continue;
            var p = hit["position"].AsVector3();
            if (p.Y > most) return 0;
            int key = Mathf.RoundToInt(p.Y / .2f);
            for (int o = -1; o <= 1; o++) if (_at.TryGetValue((x, z, key + o), out var old) && Mathf.Abs(_pos[old].Y - p.Y) < .12f) return old + 1;
            float lift = Mathf.Max(.10f, Player.Radius * (1 / up - 1) + .03f);         // a round foot stands higher on a steep stair
            bool tall = Free(p, Player.Height, lift);
            if (!tall && !Free(p, Player.Crouched, lift) && !Free(p, Player.Crawling, .025f + lift - .10f)) continue;
            _pos.Add(p);
            _next.Add(new());
            _ways.Add(new());
            _tall.Add(tall);
            _at[(x, z, key)] = _pos.Count - 1;
            return _pos.Count;
        }
        return 0;
    }

    /// <summary>Spreads from the start over everything a player can get onto or under: walking, stepping up, crouching, jumping and leaping, with all doors open.</summary>
    void Flood(params Vector3[] starts)
    {
        var saved = H.Doors.Select(d => d.Body.CollisionLayer).ToList();
        foreach (var d in H.Doors) d.Body.CollisionLayer = Usable.UseLayer;
        var q = new Queue<(int n, int x, int z)>();
        var done = new HashSet<int>();
        foreach (var start in starts)
        {
            int sx = Mathf.RoundToInt(start.X / Cell), sz = Mathf.RoundToInt(start.Z / Cell), n0 = Place(sx, sz, start.Y + .85f) - 1;
            if (n0 < 0) { Check(false, $"a place to stand at {start}"); continue; }
            if (done.Add(n0)) q.Enqueue((n0, sx, sz));
        }
        while (q.Count > 0)
        {
            var (n, x, z) = q.Dequeue();
            var here = _pos[n];
            bool edge = false;
            for (int dx = -1; dx <= 1; dx++)
                for (int dz = -1; dz <= 1; dz++)
                {
                    if (dx == 0 && dz == 0) continue;
                    int m = Place(x + dx, z + dz, here.Y + .30f) - 1;
                    if (m >= 0)
                    {
                        var there = _pos[m];
                        if (there.Y < here.Y - .35f)               // off an edge: the body has to get over it first
                        {
                            edge = true;
                            if (!Free(there with { Y = here.Y }, Player.Crouched, .06f)) m = -1;
                        }
                        if (m >= 0) Link(m, _tall[n] && _tall[m] ? By.Walk : By.Low);
                    }
                    else edge = true;
                    int up = Place(x + dx, z + dz, here.Y + .66f) - 1;
                    if (up >= 0 && up != m && _pos[up].Y > here.Y + .28f && Free(here with { Y = _pos[up].Y }, Player.Crouched, .05f)) Link(up, By.Hop);

                    void Link(int to, By how)
                    {
                        _ways[n].Add((to, how));
                        if (how == By.Walk) _next[n].Add(to);
                        if (done.Add(to)) q.Enqueue((to, x + dx, z + dz));
                    }
                }
            if (!edge || !Free(here, Player.Crouched, .10f)) continue;
            // eight directions: a step off the edge or a hop onto the next thing within arm's reach is sure, a running jump over a gap only possible
            for (int k = 0; k < 8; k++)
            {
                var way = new Vector3(Mathf.Cos(k * Mathf.Pi / 4), 0, Mathf.Sin(k * Mathf.Pi / 4));
                foreach (bool hop in new[] { false, true })
                    for (float far = .125f; far <= (hop ? 2.6f : .65f); far += far < .7f ? .125f : .25f)
                    {
                        float t = Mathf.Max(.274f, far / 4.4f), y = here.Y + (hop ? 3.29f * t - 6 * t * t : 0);
                        var at = (here + way * far) with { Y = y };
                        if (hop && far <= .126f && !Free(at with { X = here.X, Z = here.Z }, Player.Crouched, .03f)) break;
                        if (!Free(at, Player.Crouched, hop ? .24f : .06f)) break;
                        int gx = Mathf.RoundToInt(at.X / Cell), gz = Mathf.RoundToInt(at.Z / Cell), m = Place(gx, gz, y + .7f, y + (hop ? .22f : .05f)) - 1;
                        if (m < 0 || m == n || Mathf.Abs(_pos[m].Y - here.Y) < .05f && far < .6f) continue;
                        _ways[n].Add((m, far <= .65f ? By.Hop : By.Leap));
                        if (done.Add(m)) q.Enqueue((m, gx, gz));
                    }
            }
        }
        for (int i = 0; i < saved.Count; i++) H.Doors[i].Body.CollisionLayer = saved[i];
    }

    /// <summary>Everything the flood found is judged here: rooms, things to use, dead ends, ways out of the world.</summary>
    void Judge()
    {
        bool[] walk = Reach(0, false, By.Walk), any = Reach(0, false, By.Leap), home = Reach(0, true, By.Hop);
        GD.Print($"      {_pos.Count} places: {walk.Count(b => b)} upright, {_tall.Count(t => !t)} bent, {_pos.Count(p => p.Y > .3f && p.Y < 2.4f)} on furniture downstairs");
        foreach (var (n, at) in H.Places.Where(p => p.Key.StartsWith("Room_") || p.Key is "Mark_ZipStart" or "Mark_ChuteIn" or "Mark_ChuteOut" or "Mark_LadderTop" or "Mark_LadderFoot").Append(new("the couch", Main.I.Tv.StandAt)).Append(new("the computer", Main.I.Pc.StandAt)))
        {
            int best = Enumerable.Range(0, _pos.Count).Where(i => walk[i]).MinBy(i => _pos[i].DistanceSquaredTo(at));
            bool ok = _pos[best].DistanceTo(at) < .45f;
            Check(ok, $"{n.Replace("Room_", "")} can be reached upright");
            if (!ok) Blockers(at + Vector3.Up * .1f, _pos[best] + Vector3.Up * .1f);
        }
        var hut = new Vector3(-4.5f, 2.75f, -32.3f);
        Check(Enumerable.Range(0, _pos.Count).Any(i => any[i] && home[i] && _pos[i].DistanceTo(hut) < .4f), "into the hut in the tree and out again, bent");
        // whatever can be used: seen from a place one can walk to, near enough
        var space = P.GetWorld3D().DirectSpaceState;
        int things = 0;
        foreach (var u in Usable.Everything)
        {
            var shape = u.Body.GetChildren().OfType<CollisionShape3D>().First();
            var at = shape.GlobalPosition;
            bool ok = false;
            foreach (int i in Enumerable.Range(0, _pos.Count).Where(i => walk[i] && Mathf.Abs(_pos[i].Y + 1 - at.Y) < 2.2f && _pos[i].DistanceTo(at) < 3).OrderBy(i => _pos[i].DistanceSquaredTo(at)))
            {
                var eye = _pos[i] + Vector3.Up * Player.Eye;
                if (eye.DistanceTo(at) > 2.8f) continue;
                var hit = space.IntersectRay(new PhysicsRayQueryParameters3D { From = eye, To = eye + (at - eye) * 1.05f, CollisionMask = Usable.Solid | Usable.UseLayer, CollideWithAreas = true });
                if (hit.Count > 0 && hit["collider"].AsGodotObject() == u.Body) { ok = true; break; }
            }
            things++;
            Check(ok, $"\"{u.Label()}\" at {at} can be used");
        }
        Check(things > 12, $"{things} things to use");
        // dead ends, gathered into spots
        var spots = new List<(Vector3 at, int count)>();
        foreach (int i in Enumerable.Range(0, _pos.Count).Where(i => any[i] && !home[i]))
        {
            int s = spots.FindIndex(s => s.at.DistanceTo(_pos[i]) < 1);
            if (s < 0) spots.Add((_pos[i], 1)); else spots[s] = (spots[s].at, spots[s].count + 1);
        }
        foreach (var (at, count) in spots.OrderByDescending(s => s.count).Take(40)) GD.Print($"      trap at {at}, {count} places, in {House.RoomAt(at)}; around it: {string.Join(" ", Around(at))}");
        if (OS.GetCmdlineUserArgs().Contains("--fill") && spots.Count > 0)          // narrow gaps behind furniture: closed for good, see House.Fill
        {
            var old = Json.ParseString(FileAccess.GetFileAsString("res://data/fills.json")).AsGodotArray();
            foreach (int i in Enumerable.Range(0, _pos.Count).Where(i => any[i] && !home[i])) old.Add(new Godot.Collections.Array { Math.Round(_pos[i].X, 3), Math.Round(_pos[i].Y, 3), Math.Round(_pos[i].Z, 3) });
            using var file = FileAccess.Open("res://data/fills.json", FileAccess.ModeFlags.Write);
            file.StoreString(Json.Stringify(old));
        }
        Check(spots.Count == 0, $"out of every corner there is a way ({spots.Count} without)");
        var lost = _pos.Where((p, i) => any[i] && (p.Y < -2.8f || p.X < -20.5f || p.X > 14.5f || p.Z > 23 || p.Z < -36.5f)).ToList();
        Check(lost.Count == 0, "no way out of the garden" + (lost.Count > 0 ? $": {lost[0]}" : ""));
        var fell = new List<string>();
        for (int i = 0; i < _pos.Count; i++)
            if (any[i] && House.RoomAt(_pos[i]) is not ("outside" or "garage"))
                foreach (var (m, how) in _ways[i])
                    if (House.RoomAt(_pos[m]) == "outside" && _pos[i].Y - _pos[m].Y > .7f && _pos[m].Y < .2f && !fell.Any(f => f.StartsWith(House.RoomAt(_pos[i]) + " "))) fell.Add($"{House.RoomAt(_pos[i])} {_pos[i]} -> {_pos[m]} by {how}, on the way: {string.Join(" ", Path(i).Take(7).Select(k => _pos[k]))}, around: {string.Join(" ", Around(_pos[i]))}");
        Check(fell.Count == 0, "nobody falls out of a window" + string.Concat(fell.Select(f => "\n        " + f)));
    }

    /// <summary>How the flood got there, backwards.</summary>
    IEnumerable<int> Path(int to)
    {
        var from = new Dictionary<int, int> { [0] = 0 };
        var q = new Queue<int>();
        q.Enqueue(0);
        while (q.Count > 0 && !from.ContainsKey(to)) { int n = q.Dequeue(); foreach (var (m, _) in _ways[n]) if (from.TryAdd(m, n)) q.Enqueue(m); }
        for (int n = to; from.ContainsKey(n) && n != 0; n = from[n]) yield return n;
    }

    IEnumerable<string> Around(Vector3 at)
    {
        var q = new PhysicsShapeQueryParameters3D { Shape = new SphereShape3D { Radius = .6f }, CollisionMask = Usable.Solid, Transform = new Transform3D(Basis.Identity, at + Vector3.Up * .75f) };
        return P.GetWorld3D().DirectSpaceState.IntersectShape(q, 24).Select(h => (h["collider"].As<Node>()).GetParent().Name.ToString()).Distinct();
    }

    /// <summary>Says what stands in the way along a line, so a failed test names the culprit.</summary>
    void Blockers(Vector3 a, Vector3 b)
    {
        var space = P.GetWorld3D().DirectSpaceState;
        string Who(Variant c) { var n = c.As<Node>(); return $"{n.GetParent().GetParent()?.Name}/{n.GetParent().Name}/{n.Name}"; }
        for (float t = 0; t <= 1; t += .12f / a.DistanceTo(b))
        {
            var p = a.Lerp(b, t);
            var hit = space.IntersectRay(PhysicsRayQueryParameters3D.Create(p + Vector3.Up * .25f, p + Vector3.Down * 3.4f, Usable.Solid));
            if (hit.Count == 0) { GD.Print($"      {p}: no ground"); continue; }
            var g = hit["position"].AsVector3();
            var q = new PhysicsShapeQueryParameters3D { Shape = new CapsuleShape3D { Radius = Player.Radius, Height = 1.7f }, CollisionMask = Usable.Solid, Transform = new Transform3D(Basis.Identity, g + Vector3.Up * (.85f + Mathf.Max(.10f, Player.Radius * (1 / hit["normal"].AsVector3().Y - 1) + .03f))) };
            GD.Print($"      {(_pos[Nearest(g)].DistanceTo(g) < .2f ? "walked" : "NOT   ")} x {g.X:0.00} z {g.Z:0.00} ground {g.Y:0.00} up {hit["normal"].AsVector3().Y:0.00} on {Who(hit["collider"])}, in the way: {string.Join(" ", space.IntersectShape(q, 6).Select(h => Who(h["collider"])))}");
        }
    }

    int Nearest(Vector3 p)
    {
        int best = -1;
        float bd = 1e9f;
        for (int i = 0; i < _pos.Count; i++) { if (!_tall[i]) continue; float d = _pos[i].DistanceSquaredTo(p); if (d < bd) { bd = d; best = i; } }
        return best;
    }

    /// <summary>Which places can be reached from there (or, with back, from which ones one gets there) by these ways of moving.</summary>
    bool[] Reach(int from, bool back, By most)
    {
        var g = _pos.Select(_ => new List<int>()).ToList();
        void Add(int a, int b) { if (back) g[b].Add(a); else g[a].Add(b); }
        for (int i = 0; i < _ways.Count; i++) foreach (var (to, how) in _ways[i]) if (how <= most) Add(i, to);
        foreach (var (a, b) in new[] { ("Mark_ZipStart", "Mark_ZipEnd"), ("Mark_LadderTop", "Mark_LadderFoot"), ("Mark_LadderFoot", "Mark_LadderTop"), ("Mark_ChuteIn", "Mark_ChuteOut") }) Add(Nearest(H.Places[a]), Nearest(H.Places[b]));
        var seen = new bool[_pos.Count];
        var st = new Stack<int>();
        st.Push(from);
        seen[from] = true;
        while (st.Count > 0) foreach (int j in g[st.Pop()]) if (!seen[j]) { seen[j] = true; st.Push(j); }
        return seen;
    }

    List<Vector3> Route(Vector3 from, Vector3 to)
    {
        int a = Nearest(from), b = Nearest(to);
        var dist = new Dictionary<int, float> { [a] = 0 };
        var prev = new Dictionary<int, int>();
        var pq = new PriorityQueue<int, float>();
        pq.Enqueue(a, 0);
        while (pq.TryDequeue(out int n, out _))
        {
            if (n == b) break;
            foreach (int m in _next[n])
            {
                // keep away from walls: a cell with few neighbours costs more
                float c = dist[n] + _pos[n].DistanceTo(_pos[m]) * (1 + (8 - Mathf.Min(8, _next[m].Count)) * .25f) + (_pos[m].Y > _pos[n].Y + .17f ? 3 : 0);
                if (dist.TryGetValue(m, out float old) && old <= c) continue;
                dist[m] = c;
                prev[m] = n;
                pq.Enqueue(m, c + _pos[m].DistanceTo(_pos[b]));
            }
        }
        var r = new List<Vector3>();
        if (b != a && !prev.ContainsKey(b)) return null;
        for (int n = b; n != a; n = prev[n]) r.Add(_pos[n]);
        r.Reverse();
        return r;
    }

    /// <summary>Jumping, crouching, the button for the stuck, and a clumsy player who runs, jumps and crawls everywhere without a plan.</summary>
    async Task Body()
    {
        async Task At(Vector3 p, Vector3 look) { P.Teleport(p + Vector3.Up * .03f, 0); await Frames(12); Look(look); await Frames(3); }
        void Hold(string a, bool on) { if (on) Input.ActionPress(a); else Input.ActionRelease(a); }
        await At(Room("hall"), Room("hall") + new Vector3(0, 1.7f, 4));
        float floor = P.GlobalPosition.Y, top = floor;
        Press("house_jump");
        await Frames(2);
        for (int i = 0; i < 50; i++) { await Frames(1); top = Mathf.Max(top, P.GlobalPosition.Y); }
        Check(top - floor is > .38f and < .52f && P.IsOnFloor(), $"a jump goes {top - floor:0.00} m high and lands");
        await At(Room("sunroom"), Room("sunroom") + new Vector3(0, 0, 3));
        Hold("house_crouch", true);
        await Frames(40);
        Check(Mathf.Abs(P.Tall - Player.Crouched) < .03f, "ctrl crouches");
        Hold("house_crouch", false);
        await Frames(50);
        Check(!P.Low, "and up again");
        // under a piece of furniture: from an upright place straight on, where three more in a row are only for hands and knees
        var under = new List<(Vector3 from, Vector3 to)>();
        for (int i = 0; i < _pos.Count; i++)
            if (_tall[i] && House.RoomAt(_pos[i]) != "outside")
                foreach (var (dx, dz) in new[] { (1, 0), (-1, 0), (0, 1), (0, -1) })
                {
                    Vector3 Step(int k) => _pos[i] + new Vector3(dx, 0, dz) * Cell * k;
                    if (Enumerable.Range(1, 4).All(k => { int m = Place(Mathf.RoundToInt(Step(k).X / Cell), Mathf.RoundToInt(Step(k).Z / Cell), _pos[i].Y + .3f) - 1; return m >= 0 && !_tall[m] && Mathf.Abs(_pos[m].Y - _pos[i].Y) < .03f && !Free(_pos[m], Player.Crouched, .1f); })) under.Add((_pos[i], Step(3)));
                }
        GD.Print($"      low places to crawl into, in: {string.Join(", ", under.Select(u => House.RoomAt(u.from)).Distinct())}");
        Check(under.Count > 0, "there are places for hands and knees");
        var (door, inside) = under[under.Count / 2];
        P.Teleport(inside + Vector3.Up * .02f, 0);          // no room to stand there: lands beside it
        await Frames(10);
        Check(P.Fits(P.GlobalPosition, Player.Height), "nobody is ever put where there is no room to stand");
        await At(door, inside + Vector3.Up * 1.2f);
        Hold("house_crouch", true);
        await Frames(30);
        Hold("house_forward", true);
        bool low = await Until(() => new Vector2(P.GlobalPosition.X - inside.X, P.GlobalPosition.Z - inside.Z).Length() < .15f, 4);
        Hold("house_forward", false);
        Hold("house_crouch", false);
        await Frames(40);
        Check(low && P.Low, $"crawls in {House.RoomAt(inside)} at {inside} and stays down there without the key ({P.Tall:0.00} m tall)");
        await Shot("walk_00_table");
        var was = P.GlobalPosition;
        Main.I.Stuck();
        await Frames(20);
        Check(!P.Low && P.GlobalPosition.DistanceTo(was) > .5f && P.Fits(P.GlobalPosition, Player.Height, .02f), "\"I'm stuck\" puts you where there is room");
        // onto the sofa in the living room
        var sofa = H.GetChildren().OfType<Node3D>().First(n => n.Name.ToString().StartsWith("ph_sofa_02_green")).GlobalPosition;
        int seat = Enumerable.Range(0, _pos.Count).Where(i => _pos[i].Y is > .3f and < .62f && _pos[i].DistanceTo(sofa) < 1.2f).OrderBy(i => _pos[i].DistanceSquaredTo(sofa)).DefaultIfEmpty(-1).First();
        Check(seat >= 0, "the flood knows the seat of the sofa");
        // the clumsy one
        Engine.MaxPhysicsStepsPerFrame = 32;
        Engine.PhysicsTicksPerSecond = 240;
        RenderingServer.RenderLoopEnabled = false;
        Engine.TimeScale = 4;                   // four times as fast, in the same small steps
        var dice = new RandomNumberGenerator { Seed = 5 };
        bool[] home = Reach(0, true, By.Hop);
        var spots = H.Places.Where(p => p.Key.StartsWith("Room_") && !p.Key.EndsWith("street")).Select(p => (p.Key[5..], p.Value)).ToList();
        spots.Add(("couch", Main.I.Tv.StandAt));
        spots.Add(("computer", Main.I.Pc.StandAt));
        spots.Add(("chute", H.Places["Mark_ChuteOut"]));
        foreach (var d in H.Doors) if (!d.Open) d.Body.CollisionLayer = Usable.UseLayer;
        foreach (var (name, at) in spots)
        {
            P.Teleport(at + Vector3.Up * .05f, dice.RandfRange(-3, 3));
            var anchor = P.GlobalPosition;
            int still = 0;
            string bad = null;
            for (int i = 0; i < 90 && bad == null; i++)           // 90 times a third of a second
            {
                P.Yaw += dice.RandfRange(-1.3f, 1.3f);
                Hold("house_forward", dice.Randf() < .93f);
                Hold("house_run", dice.Randf() < .5f);
                Hold("house_crouch", i % 30 > 19);
                if (dice.Randf() < .5f) Press("house_jump");
                for (int k = 0; k < 20; k++) await ToSignal(GetTree(), SceneTree.SignalName.PhysicsFrame);
                var p = P.GlobalPosition;
                if (p.DistanceTo(anchor) > .3f) { anchor = p; still = 0; } else still++;
                if (still > 24) bad = "does not get away";
                if (p.Y < -4 || p.X < -21 || p.X > 15 || p.Z > 23.5f || p.Z < -37) bad = "is out of the world";
            }
            foreach (var a in new[] { "house_forward", "house_run", "house_crouch" }) Hold(a, false);
            Check(bad == null, $"stumbling about from {name}" + (bad == null ? "" : $": {bad} at {P.GlobalPosition}, {P.Tall:0.00} m tall, around: {string.Join(" ", Around(P.GlobalPosition))}"));
        }
        foreach (var d in H.Doors) if (!d.Open) d.Body.CollisionLayer = Usable.Solid | Usable.UseLayer;
        RenderingServer.RenderLoopEnabled = true;
        Engine.TimeScale = 1;
        Engine.PhysicsTicksPerSecond = 60;
        Engine.MaxPhysicsStepsPerFrame = 8;
        P.Teleport(H.Places["Mark_Start"] + Vector3.Up * .1f, 0);
        await Frames(20);
    }

    // ------------------------------------------------------------ acting like a player
    void Look(Vector3 at)
    {
        var v = at - P.Cam.GlobalPosition;
        P.Yaw = Mathf.Atan2(-v.X, -v.Z);
        P.Pitch = Mathf.Atan2(v.Y, new Vector2(v.X, v.Z).Length());
    }

    static void Press(string action)
    {
        Input.ParseInputEvent(new InputEventAction { Action = action, Pressed = true });
        Input.ParseInputEvent(new InputEventAction { Action = action, Pressed = false });
    }

    static void Tap(Key k)
    {
        foreach (bool down in new[] { true, false }) Input.ParseInputEvent(new InputEventKey { PhysicalKeycode = k, Keycode = k, Pressed = down });
    }

    async Task<bool> Use(Vector3 at, string expect)
    {
        for (int i = 0; i < 6; i++) { Look(at); await Frames(2); }
        bool hint = Main.I.Hud.HintShown.Contains(expect);
        if (!hint) { GD.Print($"      looked for \"{expect}\", saw \"{Main.I.Hud.HintShown}\" from {P.GlobalPosition}"); return false; }
        Press("house_use");
        await Frames(3);
        return true;
    }

    async Task<bool> Walk(Vector3 to, string name)
    {
        var way = Route(P.GlobalPosition, to);
        if (way == null || way.Count == 0) { Check(false, $"a way to {name}"); return false; }
        Input.ActionPress("house_run");
        int i = 0, stuck = 0;
        var last = P.GlobalPosition;
        bool ok = true;
        while (i < way.Count)
        {
            var door = H.Doors.FirstOrDefault(d => !d.Open && new Vector2(d.Middle.X - P.GlobalPosition.X, d.Middle.Z - P.GlobalPosition.Z).Length() < 1.15f && Mathf.Abs(d.Middle.Y - P.GlobalPosition.Y - 1) < .8f && way.Skip(i).Take(8).Any(w => new Vector2(d.Middle.X - w.X, d.Middle.Z - w.Z).Length() < .4f));
            if (door != null)
            {
                Input.ActionRelease("house_forward");
                await Frames(10);
                if (!await Use(door.Middle, "Open the door")) { Check(false, $"open the {door.Name} door on the way to {name}"); ok = false; break; }
                await Frames(50);
                continue;
            }
            var t = way[i];
            var flat = new Vector2(t.X - P.GlobalPosition.X, t.Z - P.GlobalPosition.Z);
            if (flat.Length() < .16f) { i++; continue; }
            P.Yaw = Mathf.LerpAngle(P.Yaw, Mathf.Atan2(-flat.X, -flat.Y), 1);
            P.Pitch = Mathf.Lerp(P.Pitch, 0, .1f);
            Input.ActionPress("house_forward", Mathf.Clamp(flat.Length() * 2.5f, .35f, 1));
            await Frames(1);
            stuck = P.GlobalPosition.DistanceTo(last) < .004f ? stuck + 1 : 0;
            last = P.GlobalPosition;
            if (stuck > 90) { for (int k = 0; k < P.GetSlideCollisionCount(); k++) { var h = P.GetSlideCollision(k); GD.Print($"      touches {(h.GetCollider() as Node)?.GetParent().Name} at {h.GetPosition()} facing {h.GetNormal()}"); }
                Check(false, $"stuck at {P.GlobalPosition} on the way to {name}"); ok = false; break; }
        }
        Input.ActionRelease("house_forward");
        Input.ActionRelease("house_run");
        await Frames(6);
        if (ok) Check(P.GlobalPosition.DistanceTo(to) < .6f, $"walked to {name}");
        return ok;
    }

    Vector3 Room(string n) => H.Places["Room_" + n];

    async Task Evening()
    {
        await Until(() => P.IsOnFloor(), 3);
        Check(P.IsOnFloor() && P.GlobalPosition.Y > -.8f, "stands in the garden");
        if (OS.GetCmdlineUserArgs().Contains("--only=tv"))          // only the television, for a quick look
        {
            Main.I.EnterScreen(Main.I.Tv);
            await Until(() => Main.I.Tv.Playing, 5);
            await Seconds(1);
            await PlayTv(Main.I.Tv);
            return;
        }
        Flood(P.GlobalPosition, H.Places["Mark_ZipEnd"]);
        Judge();
        if (OS.GetCmdlineUserArgs().Contains("--only=floor")) return;
        await Body();
        if (OS.GetCmdlineUserArgs().Contains("--only=body")) return;
        await Shot("walk_01_garden");
        foreach (var r in new[] { "vestibule", "hall", "dining", "sunroom", "breakfast", "kitchen", "powder", "living", "den" }) { if (await Walk(Room(r), r)) await Shot($"walk_02_{r}"); }
        // cookies, music box
        await Walk(H.Props["music"].GlobalPosition with { Y = 0 } + new Vector3(.40f, 0, .55f), "the music box");
        Check(await Use(H.Props["music"].GlobalPosition + Vector3.Up * .1f, "music box"), "the music box can be used");
        await Walk(new Vector3(-7.0f, 0, -5.6f), "the television");
        var tv = Main.I.Tv;
        Check(await Use(tv.Centre, "TV"), "the TV shows a hint and can be used");
        Check(await Until(() => tv.Playing, 5), "the camera went into the TV and the platformer began");
        Check(tv.Game.Get("Active").AsBool(), "the platformer is active");
        await Frames(60);
        await Shot("walk_03_tv_game");
        await PlayTv(tv);
        Tap(Key.Escape);
        Check(await Until(() => Main.I.Seated, 5), "Esc goes back to the couch");
        Check(!tv.Game.Get("Active").AsBool(), "the platformer is halted");
        await Shot("walk_04_couch");
        Tap(Key.W);
        Check(await Until(() => !P.Frozen, 4), "gets up from the couch");
        // pause menu
        Tap(Key.Escape);
        await Frames(4);
        Check(GetTree().Paused && Main.I.Hud.MenuOpen, "Esc opens the pause menu");
        await Shot("walk_05_menu");
        Tap(Key.Escape);
        await Frames(4);
        Check(!GetTree().Paused, "Esc closes it again");
        foreach (var r in new[] { "landing", "uphall", "boys", "bath", "brother", "brotherwing", "girlsleft", "backhall", "girlsright", "attic" }) { if (await Walk(Room(r), r)) await Shot($"walk_06_{r}"); }
        // out of the attic window, twice, and back in by the kitchen door
        for (int lap = 1; lap <= 2; lap++)
        {
            if (lap == 2) await Walk(Room("attic"), "attic again");
            await Walk(H.Places["Mark_ZipStart"], "the attic window");
            Check(await Use((H.SashL.GlobalPosition + H.SashR.GlobalPosition) / 2 + Vector3.Up * .7f, "zip line"), "the window offers the zip line");
            await Frames(130);
            if (lap == 1) await Shot("walk_06_zip");
            Check(await Until(() => !P.Frozen, 14) && P.GlobalPosition.DistanceTo(H.Places["Mark_ZipEnd"]) < .5f, "the zip line lands on the platform");
            if (lap == 1) { Look(new Vector3(0, 5, -4)); await Shot("walk_06_treehouse"); }
            await Walk(H.Places["Mark_LadderTop"], "the rope ladder");
            Check(await Use(H.Places["Mark_LadderTop"] + new Vector3(0, .5f, .55f), "down the rope ladder"), "the ladder goes down");
            Check(await Until(() => !P.Frozen, 9) && P.GlobalPosition.Y < 0, "back on the ground");
            await Walk(Room("kitchen"), "kitchen, over the snow");
        }
        Check(await Walk(H.Places["Mark_LadderFoot"], "the foot of the ladder") && await Use(H.Places["Mark_LadderFoot"] + new Vector3(0, 1.2f, -.65f), "Climb up"), "the ladder goes up as well");
        await Until(() => !P.Frozen, 9);
        Check(P.GlobalPosition.Y > 2, "up in the tree house by the ladder");
        await Use(H.Places["Mark_LadderTop"] + new Vector3(0, .5f, .55f), "down the rope ladder");
        await Until(() => !P.Frozen, 9);
        foreach (var r in new[] { "parents", "parentsbath" }) if (await Walk(Room(r), r)) await Shot($"walk_06_{r}");
        await Walk(H.Places["Mark_ChuteIn"], "the laundry chute");
        Check(await Use(H.Hatch.GlobalPosition + Vector3.Down * .21f, "chute"), "the chute can be used");
        await Frames(75);
        await Shot("walk_07_chute");
        Check(await Until(() => !P.Frozen, 8) && P.GlobalPosition.Y < -2.4f, "the chute ends in the basement");
        await Walk(Room("basement"), "basement");
        await Shot("walk_08_basement");
        await Walk(Room("basementback"), "basementback");
        await Walk(new Vector3(8.4f, -2.55f, -6.3f), "the computer");
        var pc = Main.I.Pc;
        Check(await Use(pc.Centre, "computer"), "the computer shows a hint and can be used");
        Check(await Until(() => pc.Playing, 5), "the camera went into the computer and the game began");
        await Frames(60);
        await Shot("walk_09_pc_game");
        Check(!Main.I.Uneasy, "the house is still as it was");
        await PlayPc(pc);
        Check(pc.Done, "the horror game was finished");
        if (pc.Playing) Tap(Key.Escape);
        Check(await Until(() => Main.I.Seated, 5), "back at the desk");
        Tap(Key.S);
        await Until(() => !P.Frozen, 4);
        Check(Main.I.Uneasy, "something in the house has changed");
        await Walk(Room("hall"), "hall, by the basement stairs");
        await Walk(new Vector3(.75f, 0, -5.1f), "the telephone");
        Look(H.Props["phone"].GlobalPosition);
        await Frames(10);
        await Shot("walk_10_telephone");
        Check(await Use(H.Props["phone"].GlobalPosition + Vector3.Up * .08f, "receiver"), "the receiver can be put back");
        await Walk(Room("steps"), "the outside steps");
        await Walk(Room("garden"), "the front garden again");
        foreach (var r in new[] { "driveway", "garage" }) if (await Walk(Room(r), r)) await Shot($"walk_11_{r}");
        // the Christmas lights: on when you come, off and on by the switch, seen from the street on foot and from the menu
        Check(H.LightsOn && !H.LightsRunning && H.Bulbs > 1000, $"the front is lit from the start, {H.Bulbs} bulbs");
        if (await Walk(Room("street"), "street")) { Look(new Vector3(0, 2.6f, 0)); await Frames(20); await Shot("walk_11_street"); }
        await Walk(new Vector3(1.1f, 0, -.85f), "the light switch");
        Check(await Use(H.Lever.GlobalPosition, "lights off") && await Until(() => !H.LightsOn && !H.LightsRunning, 1), "the switch turns them off");
        Check(await Use(H.Lever.GlobalPosition, "lights on") && H.LightsRunning, "the switch turns them on, one after the other");
        double t0 = Time.GetTicksMsec();
        Check(await Until(() => !H.LightsRunning, 3) && Time.GetTicksMsec() - t0 is > 400 and < 1800, "from end to end in about a second");
        var was = P.GlobalPosition;
        Tap(Key.Escape);
        await Frames(4);
        Check(Main.I.Hud.Street.Text == "See the lights", "the menu offers the lights");
        Main.I.Hud.Street.EmitSignal(BaseButton.SignalName.Pressed);
        await Frames(10);
        Check(!GetTree().Paused && P.GlobalPosition.DistanceTo(H.Places["Mark_Street"]) < 1, "See the lights: across the street");
        await Frames(20);
        await Shot("walk_12_lights");
        Tap(Key.Escape);
        await Frames(4);
        Check(Main.I.Hud.Street.Text == "Back inside", "the menu offers the way back");
        Main.I.Hud.Street.EmitSignal(BaseButton.SignalName.Pressed);
        await Frames(10);
        Check(P.GlobalPosition.DistanceTo(was) < .4f, "Back inside: where you were");
    }

    /// <summary>Level 1 of the platformer with a stop at the couch half way; --only=long plays all three levels and the ending.</summary>
    async Task PlayTv(GameScreen s)
    {
        var g = (TvPlatformer.PlatformerRoot)s.Game;
        var bot = _bot = new TvBot { Game = g };
        bool Playing() => g.State == TvPlatformer.Screen.Play;
        Tap(Key.Space);
        if (!Check2(await Until(() => Playing() && g.Level?.Id == 1, 6), "level 1 of the platformer starts")) return;
        await Seconds(1);
        float yaw = g.Cam.Yaw;
        Input.ParseInputEvent(new InputEventMouseMotion { Relative = new(200, 0) });
        Check(await Until(() => Mathf.Abs(g.Cam.Yaw - yaw) > .3f, 1), "the mouse turns the platformer's camera");
        bot.Reset(); bot.On = true;
        await Seconds(12);
        await Shot("walk_03_tv_level1");
        bot.On = false; bot.Free();
        int at = g.Level.At;
        Tap(Key.Escape);
        Check(await Until(() => Main.I.Seated, 5) && !g.Active, "leaving in the middle of a level");
        Tap(Key.E);
        Check(await Until(() => s.Playing, 5), "back in with E");
        await Frames(40);
        Check(g.Items.Length > 0 && g.Items[0] == "Go on", "the platformer offers to go on");
        Tap(Key.Space);
        Check(await Until(Playing, 6), "and it does");
        bool all = OS.GetCmdlineUserArgs().Contains("--only=long");
        for (int l = 1; l <= (all ? 3 : 1); l++)
        {
            Check(await Until(() => Playing() && g.Level?.Id == l, 6), $"playing level {l}");
            bot.Reset(); bot.On = true;
            await Until(() => g.State == TvPlatformer.Screen.Done, 330);
            bot.On = false; bot.Free();
            Check(g.State == TvPlatformer.Screen.Done, $"level {l} finished in {g.Level?.Time:0} s {bot.Log}");
            if (g.State != TvPlatformer.Screen.Done) return;
            await Seconds(2.6f);
            await Shot($"walk_03_tv_done{l}");
            if (all) Tap(Key.Space);
        }
        if (!all) return;
        Check(await Until(() => g.State == TvPlatformer.Screen.Ending, 6), "the ending of the platformer");
        await Seconds(8.5f);
        Tap(Key.Space);
        Check(await Until(() => s.Done, 5), "platformer finished");
    }

    async Task PlayPc(GameScreen s)
    {
        var g = (BasementHorror.HorrorRoot)s.Game;
        bool Playing() => g.Now == BasementHorror.HorrorRoot.Mode.Play;
        var bot = new HorrorBot { _g = g, Check = Check, Shot = n => n is "10-hall" or "21-wheel0" or "40-hall-flooded" or "45-behind" or "47-card" or "04-office" ? Shot("walk_09_pc_" + n[(n.IndexOf('-') + 1)..]) : Task.CompletedTask };
        AddChild(bot);
        await Until(() => g.Now == BasementHorror.HorrorRoot.Mode.Title, 8);
        await Seconds(.5f);
        await Shot("walk_09_pc_title");
        Tap(Key.E);
        if (!Check2(await Until(Playing, 4), "the horror game starts from its title")) return;
        await bot.First();
        var at = g.At;
        Tap(Key.Escape);
        Check(await Until(() => Main.I.Seated, 5) && !g.Active, "standing up in the middle of the horror game");
        await Shot("walk_09_desk");
        Tap(Key.E);
        Check(await Until(() => s.Playing, 5), "back in with E");
        await Until(() => g.Now == BasementHorror.HorrorRoot.Mode.Title, 8);
        await Seconds(.5f);
        Tap(Key.E);
        Check(await Until(Playing, 4) && g.At.DistanceTo(at) < .1f && g.Lamp && g.Key, "the horror game goes on where it was");
        await bot.Rest();
        await Until(() => s.Done, 20);
        bot.QueueFree();
    }

    TvBot _bot;
    public override void _PhysicsProcess(double delta) => _bot?.Step((float)delta);
    async Task Seconds(float s) => await Frames(Mathf.CeilToInt(s * Engine.PhysicsTicksPerSecond));
    bool Check2(bool ok, string what) { Check(ok, what); return ok; }
}
