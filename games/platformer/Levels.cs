using Godot;

namespace TvPlatformer;

/// <summary>The three levels, piece by piece. Block(length, width, gap, climb, turn). A plain jump clears about 4.5 m, two jumps 8 m.</summary>
public static class Levels
{
    public static readonly string[] Names = { "The Snowy Sill", "The Midnight Kitchen", "The Clock Tower" };

    public static void Build(Level l) { switch (l.Id) { case 1: Sill(l); break; case 2: Kitchen(l); break; default: Tower(l); break; } }

    static void Sill(Level l)
    {
        l.Start(0);
        l.Block(11, 6).Say("move").Row(3);
        l.Block(6, 5, 1.6f, 0).Say("jump").Hop(2.2f, 0.5f);
        l.Block(5, 5, 2.2f, 0.5f).Hop(2.6f, 0.6f);
        l.Block(7, 4.5f, 2.6f, 0.6f, 14).Row(3, 1.2f).Aside(-1, 2, 0.6f, 3);
        l.Block(5, 5, 1.2f, 2.8f, 10).Say("double").Row(1);
        l.Block(8, 4, 5.2f, 0, 10).Hop(3, 0);
        l.Block(9, 6, 3, 0, 16).Rest().Say("lamp");
        l.Disc(2.4f, 1.5f, 0.6f, -14);
        l.Sleep(3.4f, 3.4f, 1.6f, 0.3f, -12).Say("chime").Row(1);
        l.Sleep(3.4f, 3.4f, 1.8f, 0.3f, -12).Row(1);
        l.Block(10, 6.5f, 2, 0, -14).Hush().Say("muff").Row(4, -2);
        l.Block(6, 4, 2.6f, 0.6f, -10).Aside(1, 2.4f, 0.8f, 3).Hop(3.2f, 0.4f, 1, 1.3f, -12);
        l.Disc(1.8f, 3.2f, 0.4f, -12).Row(1);
        l.Disc(1.6f, 3.2f, 0.4f, -12).Row(1);
        l.Disc(1.6f, 3.2f, 0.4f, -10).Row(1);
        l.Block(8, 6, 2.8f, 0, -10).Rest();
        l.Move(3.6f, 3.6f, 1.4f, 0, new(0, 0, 8), 7, 12).Say("tray").Row(0);
        l.Block(6, 5, 1.4f, 0, 0).Row(3);
        l.Move(3.6f, 3.6f, 1.2f, 0, new(0, 4, 2), 6, 14);
        l.Block(9, 5, 1.4f, 0, 14).Row(4, 1.4f).Aside(1, 2.6f, 0.6f, 3);
        l.Biscuit(1.6f, 2.4f, 0, 16).Say("biscuit").Row(1);
        l.Biscuit(1.6f, 2.4f, 0.2f, 14).Row(1);
        l.Biscuit(1.6f, 2.4f, 0.2f, 14).Row(1);
        l.Block(8, 6, 2.4f, 0, 12).Rest();
        l.Block(10, 6, 4.8f, 0.4f, 10).Hush(1, 0.3f).Row(3, 2);
        l.Block(5, 4, 1, 2.6f, -8).Row(1).Hop(5.4f, 0, 3, 1.8f, -12);
        l.Sleep(3.2f, 3.2f, 1.8f, 0, -12);
        l.Disc(2, 2.2f, 0.4f, -14).Row(1);
        l.Sleep(3, 3, 2, 0.4f, -14).Row(1);
        l.Sleep(3, 3, 2, 0.4f, -14).Row(1);
        l.Block(7, 5, 2, 0, -12).Row(3);
        l.Move(3.4f, 3.4f, 1.2f, 0, new(4.5f, 0, 5), 6.5f, -10);
        l.Disc(2.2f, 1.4f, 0.6f, -6).Row(1);
        l.Block(13, 8, 3, 0.5f, 0).Row(4).Finish();
    }

    static void Kitchen(Level l)
    {
        l.Start(1);
        l.Block(10, 6).Row(3).Hop(3.4f, 0.4f);
        l.Block(6, 5, 3.4f, 0.4f, -10);
        l.Biscuit(1.7f, 2.6f, 0.3f, -12).Row(1);
        l.Biscuit(1.6f, 2.8f, 0.3f, -12).Row(1);
        l.Biscuit(1.6f, 2.8f, 0.3f, -12).Row(1);
        l.Block(8, 5, 2.8f, 0, -12).Hush().Row(3, 1.6f).Aside(-1, 2.8f, 0.8f, 3);
        l.Disc(4.6f, 2.4f, 0.3f, -8).Sweep(1.5f).Say("sweep");
        l.Block(8, 6, 2.6f, 0.4f, 0).Rest().Row(2, -1.5f);
        l.Move(3.4f, 3.4f, 1.2f, 0, new(0, 0, 7), 6, 12);
        l.Move(3.4f, 3.4f, 2.2f, 0.4f, new(0, 4.5f, 0), 6, 12, 0.25f);
        l.Block(7, 5, 1.6f, 0, 14).Row(3).Hop(6, 0, 3, 2, 12);
        l.Block(5, 4.5f, 6, 0, 12);
        l.Sleep(3, 3, 2.4f, 0.4f, 14).Row(1);
        l.Sleep(3, 3, 2.6f, 0.4f, 14).Row(1);
        l.Biscuit(1.6f, 2.6f, 0.2f, 12).Row(1);
        l.Sleep(3, 3, 2.4f, 0.2f, 12).Row(1);
        l.Block(9, 6, 2.4f, 0, 10).Rest().Aside(1, 3, 1, 3);
        l.Disc(4.8f, 2.8f, 0.4f, 8).Sweep(-1.35f, 2).Row(2, 3);
        l.Block(5, 4, 2, 0.6f, 0).Row(1);
        l.Block(5, 4, 1, 2.8f, -10).Row(1);
        l.Block(11, 6, 3.4f, 0, -12).Hush().Row(4, -2);
        l.Move(3.2f, 3.2f, 1.2f, 0, new(5, 0, 5), 6, -10);
        l.Biscuit(1.6f, 1.8f, 0.4f, -8).Row(1);
        l.Biscuit(1.5f, 3, 0.4f, -14).Row(1);
        l.Block(8, 6, 3, 0.2f, -14).Rest().Row(2, -1.6f);
        l.Sleep(2.8f, 2.8f, 2.6f, 0.8f, -14).Row(1);
        l.Sleep(2.8f, 2.8f, 2.6f, 0.8f, -14).Row(1);
        l.Sleep(2.8f, 2.8f, 2.6f, 0.8f, -14).Row(1);
        l.Disc(4.6f, 2.8f, 0.4f, -12).Sweep(1.7f, 2);
        l.Block(6, 4, 2.6f, 0.4f, 0).Hop(6.4f, 0.4f, 3, 2, -12).Aside(-1, 3, 1, 3);
        l.Block(5, 5, 6.4f, 0.4f, -12);
        l.Biscuit(1.5f, 3, 0.3f, -10).Row(1);
        l.Biscuit(1.5f, 3, 0.3f, -10).Row(1);
        l.Move(3.2f, 3.2f, 2, 0, new(0, 5, 3), 6.5f, -8);
        l.Block(13, 8, 2, 0.4f, 0).Row(4).Finish();
    }

    static void Tower(Level l)
    {
        l.TowerMid = new(24, 0, -8);
        l.Start(0);
        l.Block(9, 5).Row(3).Hop(3.4f, 0.6f, 1, 1.3f, -14);
        l.Cog(3, 3.4f, 0.6f, 0.5f, -14).Say("cog").Row(1);
        l.Cog(3, 1.8f, 0.6f, -0.6f, -20).Row(1);
        l.Block(9, 4.5f, 3, 0.6f, -20).Pend(3.2f).Say("pend").Row(2);
        l.Block(6, 5, 2.4f, 0.8f, -22).Rest();
        l.Biscuit(1.6f, 3, 0.6f, -20).Row(1);
        l.Cog(2.6f, 2.8f, 0.6f, 0.8f, -20);
        l.Biscuit(1.5f, 3, 0.6f, -20).Row(1);
        l.Block(6, 5, 2.8f, 0.6f, -20).Hush();
        l.Move(3.2f, 3.2f, 1.2f, 0, new(0, 5, 1), 6, -18);
        l.Block(7, 4.5f, 1.6f, 0, -18).Rest().Row(2, -1.4f);
        l.Sleep(2.8f, 2.8f, 2.8f, 0.7f, -20).Row(1);
        l.Sleep(2.8f, 2.8f, 2.8f, 0.7f, -20).Row(1);
        l.Cog(2.8f, 2.8f, 0.5f, -0.7f, -18).Row(1);
        l.Block(10, 4.5f, 2.8f, 0.6f, -18).Pend(2.8f, 0.2f).Row(2);
        l.Disc(4.4f, 2.6f, 0.6f, -22).Sweep(1.5f, 2);
        l.Block(6, 5, 2.8f, 0.6f, -20).Rest().Hop(6.2f, 0.6f, 3, 2, -20);
        l.Cog(2.8f, 6.2f, 0.6f, 0.7f, -20);
        l.Biscuit(1.5f, 3, 0.6f, -18).Row(1);
        l.Sleep(2.8f, 2.8f, 2.8f, 0.6f, -18).Row(1);
        l.Biscuit(1.5f, 3, 0.6f, -18).Row(1);
        l.Block(6, 5, 2.8f, 0.4f, -16).Rest().Row(2, 1.5f);
        l.Move(3, 3, 1.4f, 0, new(0, 1, 6), 5.6f, -14);
        l.Move(3, 3, 2, 0.4f, new(0, 5, 0), 5.6f, -20, 0.3f);
        l.Block(8, 5, 1.8f, 0, -16).Hush(1, 0.4f).Row(3, 1.6f);
        l.Block(10, 4, 3, 0.6f, -20).Pend(2.6f).Row(2);
        l.Block(6, 5, 2.6f, 0.6f, -20).Rest();
        l.Sleep(2.6f, 2.6f, 3, 0.8f, -20).Row(1);
        l.Cog(2.4f, 3, 0.6f, 1, -18);
        l.Sleep(2.6f, 2.6f, 3, 0.8f, -18).Row(1);
        l.Sleep(2.6f, 2.6f, 3, 0.8f, -18).Row(1);
        l.Disc(4.4f, 2.8f, 0.4f, -18).Sweep(-1.7f, 2);
        l.Block(5, 4, 1.4f, 2.8f, -16).Rest().Row(1).Hop(6.6f, 0.4f, 3, 2, -18);
        l.Cog(2.8f, 6.6f, 0.4f, -0.8f, -18);
        l.Biscuit(1.5f, 3, 0.6f, -18).Row(1);
        l.Biscuit(1.5f, 3, 0.6f, -18).Row(1);
        l.Move(3, 3, 1.8f, 0, new(0, 6, 2), 6, -18);
        l.Block(13, 9, 2, 0.6f, -14).Row(4).Finish();
    }
}
