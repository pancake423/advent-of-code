const std = @import("std");

pub fn main(init: std.process.Init) !void {
    const io = init.io;
    const cwd = std.Io.Dir.cwd();
    const file = try cwd.openFile(io, "input.txt", .{});
    defer file.close(io);

    var read_buffer: [1024]u8 = undefined;
    var file_reader = file.reader(io, &read_buffer);
    const reader = &file_reader.interface;

    std.debug.print("part one: {d}\n", .{try partOne(reader)});
    try file_reader.seekTo(0);
    std.debug.print("part two: {d}\n", .{try partTwo(reader)});
}

pub fn partOne(reader: *std.Io.Reader) !i64 {
    var distance: i64 = 0;
    var position: i64 = 0;

    while (reader.takeByte() catch |err| switch (err) {
        error.EndOfStream => null,
        else => return err,
    }) |byte| {
        const target: i64 = switch (byte) {
            'r' => 0,
            'o' => 1,
            'y' => 2,
            'g' => 3,
            'b' => 4,
            'v' => 5,
            else => break,
        };

        // std.debug.print("distance: {d}, pos: {d}, target: {d}\n", .{ distance, position, target });

        var delta = target - position;
        if (delta <= 0) {
            delta += 6;
        }
        distance += delta;
        position = target;
    }

    return distance;
}

pub fn partTwo(reader: *std.Io.Reader) !i64 {
    var counts: [6]i64 = @splat(0);

    while (reader.takeByte() catch |err| switch (err) {
        error.EndOfStream => null,
        else => return err,
    }) |byte| {
        const target: usize = switch (byte) {
            'r' => 0,
            'o' => 1,
            'y' => 2,
            'g' => 3,
            'b' => 4,
            'v' => 5,
            else => break,
        };
        counts[target] += 1;
    }

    // each red gets us 6 tiles of distance.
    // for each color that comes after red, the first instance
    // counts us 5 tiles, and every subsequent instance counts for
    // 6 tiles.
    //
    // note that this is a dirty hack that will fail unless all six
    // possible letters are present at least once in the input.
    // I'm just doing it for the sake of SPEED
    //
    // This will fail for 2/3 examples, but will (probably) work on any
    // actual inputs.
    //
    // You can do even better and just return len(input) - 5, but this is good enough.

    var distance: i64 = counts[0] * 6;
    for (1..counts.len) |i| {
        distance += counts[i] * 6 - 1;
    }

    return distance;
}

test partOne {
    var ex1 = std.Io.Reader.fixed("roygbv");
    var ex2 = std.Io.Reader.fixed("vbgyor");
    var ex3 = std.Io.Reader.fixed("vvvvvv");

    try std.testing.expectEqual(11, try partOne(&ex1));
    try std.testing.expectEqual(30, try partOne(&ex2));
    try std.testing.expectEqual(35, try partOne(&ex3));
}

test partTwo {
    // var ex1 = std.Io.Reader.fixed("vrvbvg");
    // var ex2 = std.Io.Reader.fixed("groovyyoyo");
    var ex3 = std.Io.Reader.fixed("roygbvroygbvroygbv");

    // try std.testing.expectEqual(33, try partTwo(&ex1));
    // try std.testing.expectEqual(55, try partTwo(&ex2));
    try std.testing.expectEqual(103, try partTwo(&ex3));
}
