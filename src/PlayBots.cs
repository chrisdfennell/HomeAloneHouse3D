using Godot;
using System;
using System.Collections.Generic;
using System.Linq;
using System.Threading.Tasks;
using BasementHorror;
using TvPlatformer;

namespace ChristmasHouse;

/// <summary>Plays the basement game by its own rules with key presses and mouse movement only.</summary>
public partial class HorrorBot : Node
{
    public HorrorRoot _g;
    public Action<bool, string> Check;
    public Func<string, Task> Shot;
    readonly Dictionary<Key, bool> _down = new();

    /// <summary>n drawn frames, and for longer waits never less than n sixtieths of a second.</summary>
    async Task Frames(int n)
    {
        ulong end = Time.GetTicksMsec() + (n > 1 ? (ulong)n * 1000 / 60 : 0);
        for (int i = 0; i < n || Time.GetTicksMsec() < end; i++) await ToSignal(GetTree(), SceneTree.SignalName.ProcessFrame);
    }

    /// <summary>From the start of the run to the last card.</summary>
    public async Task First() { await Office(); }
    public async Task Rest() { await MainsOn(); for (int i = 0; i < 3; i++) await DoSluice(i); await Last(); }

    void Press(Key k, bool on)
    {
        if (_down.GetValueOrDefault(k) == on && Input.IsPhysicalKeyPressed(k) == on) return; _down[k] = on;
        Input.ParseInputEvent(new InputEventKey { PhysicalKeycode = k, Keycode = k, Pressed = on });
    }
    void LiftAll() { foreach (var k in _down.Keys.ToArray()) Press(k, false); }
    async Task Tap(Key k) { Press(k, true); await Frames(3); Press(k, false); await Frames(3); }

    float Aim(Vector3 at)
    {
        var eye = new Vector3(_g.At.X, 1.6f + World.FloorY(_g.At), _g.At.Z); var d = at - eye;
        float yaw = Mathf.Wrap(MathF.Atan2(-d.X, -d.Z) - _g.Yaw, -Mathf.Pi, Mathf.Pi), pitch = MathF.Atan2(d.Y, new Vector2(d.X, d.Z).Length()) - _g.Pitch;
        if (yaw < -2.9f) yaw += Mathf.Tau; // exactly behind: always turn the same way round
        var m = new Vector2(-Mathf.Clamp(yaw, -.09f, .09f), -Mathf.Clamp(pitch, -.06f, .06f)) / .0023f;
        if (m.Length() > 1) Input.ParseInputEvent(new InputEventMouseMotion { Relative = m, Position = new Vector2(640, 360) });
        return MathF.Abs(yaw);
    }

    /// Keeps doing what the rules say: softly in the water, still when he is close, fast on the dry.
    bool _brave; bool _noShift; string _trace = ""; float _gap;

    async Task<bool> GoTo(Vector3 goal, float close = .35f, float limit = 240)
    {
        var path = Route(_g.At, goal); if (path == null) { GD.Print($"  no route from {_g.At} to {goal}"); return false; }
        float t = 0; int caught = _g.TimesCaught;
        while (path.Count > 0)
        {
            if (_g.Now == HorrorRoot.Mode.Page) { LiftAll(); await Frames(25); await Tap(Key.E); continue; }
            if (_g.TimesCaught != caught || _g.Now == HorrorRoot.Mode.Caught) { LiftAll(); if (_brave) return false; GD.Print($"  caught at {_g.At}, him {_g.Him.State()} {_g.Him.At}, before: {_trace}"); while (_g.Now != HorrorRoot.Mode.Play) await Frames(1); caught = _g.TimesCaught; path = Route(_g.At, goal); continue; }
            var p = path[0]; float d = Flat(p, _g.At); if (d < (path.Count == 1 ? close : .3f)) { path.RemoveAt(0); continue; }
            bool wet = _g.Place.Wet(_g.At) || _g.Place.Wet(p); bool beside = _g.Him.Here && Flat(_g.Him.At, _g.At) < 3.4f && (wet || _g.Place.Wet(p)) && !_noShift;
            float gap = Flat(_g.Him.At, _g.At); if (beside && _g.Him.Is == Gaugeman.Mood.Leave && gap > _gap + .005f) beside = false; _gap = gap;
            // on the dry with him at the edge: let him go first
            float off = Aim(new Vector3(p.X, _g.At.Y + (wet ? .9f : 1.5f), p.Z));
            Press(Key.Shift, wet && !_noShift); Press(Key.W, off < .35f && !beside);
            _trace = (_g.Him.Here && Flat(_g.Him.At, _g.At) < 3.6f) ? (_trace + $" {Flat(_g.Him.At, _g.At):0.0}{_g.Him.Is.ToString()[0]}{(beside ? "s" : "m")}") : ""; if (_trace.Length > 400) _trace = _trace[^400..];
            await Frames(1); t += (float)GetProcessDeltaTime(); if (t > limit) { GD.Print($"  too slow: at {_g.At} for {goal}, him {_g.Him.State()} {_g.Him.At}, {_g.Now}, W {Input.IsPhysicalKeyPressed(Key.W)} yaw {_g.Yaw} to {path[0]} off {off} beside {beside} path {path.Count} caught {_g.TimesCaught}"); LiftAll(); return false; }
        }
        Press(Key.W, false); Press(Key.Shift, false); return true;
    }

    static float Flat(Vector3 a, Vector3 b) => new Vector2(a.X - b.X, a.Z - b.Z).Length();

    /// Shortest way on a half-meter grid where a person fits.
    List<Vector3> Route(Vector3 from, Vector3 to)
    {
        const float S = .5f; int w = World.W * 4, h = World.H * 4; int Id(Vector3 p) => Mathf.RoundToInt(p.Z / S) * w + Mathf.RoundToInt(p.X / S); Vector3 P(int i) => new(i % w * S, 0, i / w * S);
        var cost = new Dictionary<int, float>(); var prev = new Dictionary<int, int>(); var q = new PriorityQueue<int, float>(); var free = new Dictionary<int, bool>();
        bool Free(int i) => free.TryGetValue(i, out var f) ? f : free[i] = _g.Place.Free(P(i), .40f);
        int s = Id(from), e = Id(to); if (!Free(e)) { e = Enumerable.Range(0, w * h).Where(i => Flat(P(i), to) < 1.2f && Free(i)).OrderBy(i => Flat(P(i), to)).DefaultIfEmpty(-1).First(); if (e < 0) return null; }
        cost[s] = 0; q.Enqueue(s, 0);
        while (q.TryDequeue(out int c, out float at))
        {
            if (c == e) { var o = new List<Vector3>(); for (int i = e; i != s; i = prev[i]) o.Add(P(i)); o.Reverse(); if (o.Count == 0) o.Add(P(e)); return o; }
            if (at > cost[c]) continue;
            foreach (int n in new[] { c + 1, c - 1, c + w, c - w }) { if (n < 0 || n >= w * h || !Free(n)) continue; float k = at + (_g.Place.Wet(P(n)) ? 3 : 1); if (!cost.TryGetValue(n, out var old) || k < old) { cost[n] = k; prev[n] = c; q.Enqueue(n, k); } }
        }
        return null;
    }

    async Task<bool> Use(Vector3 stand, Vector3 at, Func<bool> done, string what, float hold = 0)
    {
        for (int go = 0; go < 6; go++)
        {
            if (!await GoTo(stand)) return false;
            for (int i = 0; i < 70; i++) { Aim(at); await Frames(1); }
            Press(Key.E, true); float t = 0;
            do { Aim(at); await Frames(1); t += (float)GetProcessDeltaTime(); } while (t < hold + .4f && !done() && _g.Now is HorrorRoot.Mode.Play or HorrorRoot.Mode.Page && t < hold + .4f);
            Press(Key.E, false); await Frames(4);
            if (done()) { GD.Print($"  ok: {what} at {_g.Played:0} s"); return true; }
        }
        Check(false, what + $" (prompt '{_g.Glass.Prompt}')"); return false;
    }

    async Task ClosePage() { await Frames(25); while (_g.Now == HorrorRoot.Mode.Page) { await Tap(Key.E); await Frames(22); } }

    async Task Office()
    {
        await Frames(30); await Shot("04-office");
        await Use(new(4, 0, 43.2f), new(2.7f, 1.1f, 43.2f), () => _g.Lamp, "lamp taken");
        await Use(new(10.5f, 0, 41.5f), new(11.05f, 1.35f, 40.1f), () => _g.Key, "key taken"); await Frames(25); await Shot("05-rules"); await ClosePage(); await Shot("06-board");
        await Use(new(7, 0, 41.2f), new(7, 1.3f, 39), () => _g.Place.Doors['A'].Open, "gate opened"); await Frames(80);
    }

    async Task MainsOn()
    {
        await GoTo(new(7, 0, 38.8f)); for (int i = 0; i < 260; i++) { Aim(new(7, .6f, 30)); await Frames(1); }
        await Shot("07-gallery");
        await Use(new(7, 0, 25), new(7, 1.3f, 23), () => _g.Place.Doors['S'].Open, "switch room opened"); await Frames(80);
        await Use(new(7, 0, 17.6f), new(7, 1.5f, 16.2f), () => _g.Mains, "mains on", 1); await Shot("08-switch");
        await Use(new(17, 0, 27), new(19, 1.3f, 27), () => _g.Place.Doors['E'].Open, "pump hall opened"); await Frames(80); await Shot("09-gallery-lit");
        await GoTo(new(21, 0, 27)); for (int i = 0; i < 60; i++) { Aim(new(31, 1.8f, 26)); await Frames(1); } await Shot("10-hall");
    }

    static readonly (Vector3 outside, Vector3 door, char c, Vector3 stand, Vector3 wheel)[] Sluice =
    {
        (new(31, 0, 19), new(31, 1.3f, 17), 'N', new(31, 0, 3.6f), new(31, 1.35f, 2.4f)),
        (new(41, 0, 27), new(43, 1.3f, 27), 'F', new(63, 0, 3.6f), new(63, 1.35f, 2.4f)),
        (new(31, 0, 33), new(31, 1.3f, 35), 'C', new(18.2f, 0, 45), new(19.5f, 1.35f, 45)),
    };

    async Task DoSluice(int n)
    {
        var s = Sluice[n];
        if (!_g.Place.Doors[s.c].Open) await Use(s.outside, s.door, () => _g.Place.Doors[s.c].Open, "door " + s.c); await Frames(80);
        await GoTo(s.door with { Y = 0 }); for (int i = 0; i < 90; i++) { Aim(n == 0 ? new(31, .4f, 6) : n == 1 ? new(47, .5f, 18) : new(31, .4f, 42)); await Frames(1); } await Shot($"1{n + 1}-room{n}");
        await Use(s.stand, s.wheel, () => _g.Shut[n], "sluice " + (n + 1), 5.2f); await Shot($"2{n + 1}-wheel{n}");
        if (_g.Him.Here) { for (int i = 0; i < 150; i++) { Aim(_g.Him.At with { Y = -.8f }); await Frames(1); } await Shot($"3{n + 1}-him{n}"); }
        await GoTo(n == 0 ? new(31, 0, 9) : n == 1 ? new(57, 0, 9) : new(24, 0, 43)); for (int i = 0; i < 90; i++) { Aim(n == 0 ? new(24, .5f, 3) : n == 1 ? new(47, .6f, 11) : new(30, .6f, 43)); await Frames(1); } await Shot($"3{n + 1}-back{n}");
    }

    async Task Last()
    {
        
        await GoTo(new(31, 0, 29.2f)); for (int i = 0; i < 200; i++) { Aim(new(26, -.5f, 33)); await Frames(1); } await Shot("40-hall-flooded");
        for (int i = 0; i < 90; i++) { Aim(new(31, 1.45f, 27)); await Frames(1); }
        await Tap(Key.E); await Frames(30); await Shot("41-terminal"); Check(_g.Now == HorrorRoot.Mode.Page, "terminal opens");
        Press(Key.E, true); await Frames(200); Press(Key.E, false); Check(_g.Pumps, "pumps run"); await Frames(60); await Shot("42-pumps");
        await GoTo(new(48.9f, 0, 41)); for (int i = 0; i < 90; i++) { Aim(new(49.3f, 1.1f, 49)); await Frames(1); } await Shot("43-cellar");
        await Use(new(50, 0, 47.2f), new(49.3f, 1.3f, 48.75f), () => _g.Now == HorrorRoot.Mode.Ending, "sat down");
        await Frames(290); await Shot("44-screen"); await Frames(360); await Shot("45-behind"); await Frames(130); await Shot("45b-behind"); await Frames(290); await Shot("46-screen2");
        for (int i = 0; i < 600 && _g.Now != HorrorRoot.Mode.Card; i++) await Frames(1); await Frames(560); await Shot("47-card");
        
        
    }
}

/// <summary>Plays with a pad: only stick and button events, at the real physics.</summary>
public class TvBot
{
    public PlatformerRoot Game; public bool On, Trace; public string Log = "";
    int cur, stuck; bool jumpDown, chimeDown; bool hop; float t, pressedAt; readonly Dictionary<int, int> trouble = new(); int falls, hits;

    public void Reset() { cur = 0; hop = false; Log = ""; trouble.Clear(); falls = Game.Falls; hits = Game.Hits; }
    public void Free() { Stick(Vector2.Zero); Btn(JoyButton.A, ref jumpDown, false); Btn(JoyButton.X, ref chimeDown, false); }
    static void Btn(JoyButton b, ref bool was, bool now) { if (was == now) return; was = now; Input.ParseInputEvent(new InputEventJoypadButton { ButtonIndex = b, Pressed = now }); }
    void Stick(Vector2 world)
    {
        var v = world.LimitLength(1); if (v.Length() > 0.01f) v = v.Normalized() * (0.2f + 0.8f * v.Length()); if (Game.Cam != null) v = v.Rotated(Game.Cam.Yaw);
        using var x = new InputEventJoypadMotion { Axis = JoyAxis.LeftX, AxisValue = v.X }; using var y = new InputEventJoypadMotion { Axis = JoyAxis.LeftY, AxisValue = v.Y }; Input.ParseInputEvent(x); Input.ParseInputEvent(y);
    }
    static Vector2 F(Vector3 v) => new(v.X, v.Z);

    public void Step(float dt)
    {
        if (!On || Game.State != TvPlatformer.Screen.Play || Game.Level == null) return;
        var h = Game.Hero; var l = Game.Level; var p = h.GlobalPosition; t += dt; bool jump = false, chime = false; Vector2 wish = Vector2.Zero; float now = l.Time;
        if (Game.Falls != falls || Game.Hits != hits) { Log += $" [{(Game.Falls != falls ? "fell" : "hit")} at {cur}]"; falls = Game.Falls; hits = Game.Hits; }
        if (h.Grounded)
        {
            hop = false; float best = 99; int was = cur;
            for (int i = 0; i < l.Route.Count; i++) { var q = l.Route[i]; var d = p - q.Top; if (Mathf.Abs(d.Y) > 0.7f) continue; var f = new Vector3(d.X, 0, d.Z); float e = f.Length() < 0.01f ? 0 : f.Length() / q.Reach(f.Normalized()); if (e < 1.35f && e < best) { best = e; cur = i; } }
            stuck = was == cur ? stuck + 1 : 0;
        }
        var s = l.Route[cur];
        if (cur == l.Route.Count - 1 && h.Grounded) { var to = F(l.End.GlobalPosition - p); Stick(to.Normalized()); Btn(JoyButton.A, ref jumpDown, false); return; }
        var n = l.Route[Mathf.Min(cur + 1, l.Route.Count - 1)];
        Vector3 Top(Stop q, float ahead) => q.Body is Mover m ? m.At(now + ahead) : q.C;

        if (h.Grounded)
        {
            var o = F(s.Out); var side = new Vector2(-o.Y, o.X); var rel = F(p - s.Top); float along = rel.Dot(o), off = rel.Dot(side); float edge = s.HOut - 0.3f;
            bool ready = true;
            if (n.Body is Sleeper sl && sl.Left < 1.3f) ready = false;
            for (int i = cur + 1; i <= Math.Min(cur + 2, l.Route.Count - 1); i++) if (l.Route[i].Body is Sleeper z && z.Left < 3 && z.GlobalPosition.DistanceTo(p) < 8) chime = true;
            foreach (var m in l.Muffs) if (m.Alive && m.Pos.DistanceTo(p) < 5.2f) chime = true;
            if (s.Body is Mover || n.Body is Mover)
            {
                float air = 0.5f; var a = Top(s, 0) + s.Out * s.HOut; var b = Top(n, air) - n.In * n.HIn; float gap = F(b - a).Dot(o), up = b.Y - a.Y;
                if (gap > Mathf.Max(n.Gap, 1.2f) + 1.2f || Mathf.Abs(up) > 1.4f) ready = false;
            }
            var goal = o * edge; bool pendWait = false;
            if (s.Pend != null && along < 0.6f)
            {
                bool Clear(float from) { for (float u = 0; u < 1.1f; u += 0.05f) { var at = p + new Vector3(o.X, 0, o.Y) * Mathf.Max(0, u - from) * 6.4f; if (s.Pend.Bob(now + u).DistanceTo(at + Vector3.Up * 0.55f) < 1.45f) return false; } return true; }
                float hold = -2.7f; if (along > hold - 0.4f && along < -1.2f && !Clear(0.1f)) { goal = o * hold; pendWait = true; } else if (along <= hold - 0.4f) goal = o * hold;
            }
            if (s.Sweep != null)
            {
                if (along < 0.5f && Mathf.Abs(off) < 1.5f) goal = o * (along + 1.2f) + side * (off >= 0 ? 1.9f : -1.9f);
                for (float u = 0.06f; u < 0.24f; u += 0.03f) if (s.Sweep.Hits(p + h.Vel * u, now + u)) { jump = true; hop = true; }
                if (rel.Length() > s.Sweep.Reach + 0.5f) jump = false;
            }
            bool near = along > edge - 0.55f; bool crumb = s.Body is Crumb;
            if (near && ready) { jump = true; wish = (F(Top(n, 0.4f) - p)).Normalized(); }
            else { if (!ready && !crumb) goal = o * Mathf.Max(0, edge - 0.9f); var d = goal - rel; wish = d.Length() < 0.12f ? Vector2.Zero : d.Length() > 0.8f || (ready && !pendWait) ? d.Normalized() : d / 0.8f * 0.7f; }
            if (stuck > 60 * 14) { stuck = 0; Log += $" [slow at {cur}]"; }
            if (h.Hurt > 0 && h.Hurt < 5 && stuck < 40 && s.Pend != null) wish *= 0.5f;
        }
        else
        {
            var goalStop = hop ? s : n; float vy = h.Vel.Y;
            float Land(float ty) { float up = vy > 0 ? vy * vy / 48 : 0, tu = vy > 0 ? vy / 24 : 0, drop = p.Y + up - ty; return drop < 0 ? -1 : tu + (Mathf.Sqrt(Mathf.Max(0, vy < 0 ? vy * vy : 0) + 72 * drop) - (vy < 0 ? -vy : 0)) / 36; }
            var top = Top(goalStop, 0); float tl = Land(top.Y + 0.05f); top = Top(goalStop, Mathf.Max(0.05f, tl)); tl = Land(top.Y + 0.05f);
            Vector2 aim;
            if (hop) { var o = F(s.Out); var side = new Vector2(-o.Y, o.X); var rel = F(p - s.C); aim = F(s.C) + o * Mathf.Min(rel.Dot(o) + 2, s.HOut - 0.6f) + side * (rel.Dot(side) >= 0 ? 1.9f : -1.9f) * (rel.Dot(o) < 0.6f ? 1 : 0.4f); }
            else aim = F(top) - F(n.In) * (n.HIn - Mathf.Min(n.HIn * 0.85f, 1.3f));
            var d = aim - F(p); wish = d / Mathf.Max(0.12f, tl < 0 ? 0.5f : tl) / Hero.Speed;
            bool shortOf = !hop && !(vy <= 0 && Mathf.Abs(p.Y - top.Y) < 0.35f && d.Length() < n.HIn + 0.6f) && (tl < 0 || d.Length() - Mathf.Min(n.HIn, 0.9f) > Hero.Speed * tl * 0.97f);
            if (shortOf && vy < 1 && h.DoubleReady && !jumpDown) jump = true;
            else if (shortOf && vy < -1 && !h.DoubleReady && h.ChimeReady) chime = true;
            if (vy > 1) jump = jumpDown;    // keep holding on the way up
        }
        if (Trace && Engine.GetPhysicsFrames() % 6 == 0) GD.Print($"at {t:0.0} cur {cur} {(h.Grounded ? "G" : "a")} p {p:0.0} v {h.Vel:0.0} next {Top(n, 0):0.0} wish {wish:0.0} jump {jump} chime {chime}");
        Stick(wish); bool press = jump && !(h.Grounded && jumpDown) || jumpDown && t - pressedAt < 0.1f;   // events arrive a step later: hold on
        if (press && !jumpDown) pressedAt = t; Btn(JoyButton.A, ref jumpDown, press); Btn(JoyButton.X, ref chimeDown, chime && h.ChimeReady && !chimeDown);
    }
}
