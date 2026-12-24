#!/usr/bin/env python3
import argparse
import json
import math
import struct
from collections import Counter, defaultdict
from pathlib import Path
from xml.sax.saxutils import escape


class Mesh:
    def __init__(self):
        self.vertices = []
        self.triangles = []

    def vertex(self, value):
        self.vertices.append(tuple(float(component) for component in value))
        return len(self.vertices) - 1

    def triangle(self, a, b, c):
        self.triangles.append((a, b, c))

    def quad(self, a, b, c, d):
        self.triangle(a, b, c)
        self.triangle(a, c, d)


def rounded_rectangle(width, depth, radius, segments):
    hx = width / 2.0
    hy = depth / 2.0
    radius = max(0.01, min(radius, hx - 0.01, hy - 0.01))
    corners = [
        (hx - radius, hy - radius, 0.0, 90.0),
        (-hx + radius, hy - radius, 90.0, 180.0),
        (-hx + radius, -hy + radius, 180.0, 270.0),
        (hx - radius, -hy + radius, 270.0, 360.0),
    ]
    points = []
    for cx, cy, start, end in corners:
        for index in range(segments + 1):
            angle = math.radians(start + (end - start) * index / segments)
            points.append((cx + radius * math.cos(angle), cy + radius * math.sin(angle)))
    return points


def add_ring(mesh, points, z):
    return [mesh.vertex((x, y, z)) for x, y in points]


def make_cup(width, depth, height, wall, floor, radius, segments):
    if min(width - 2 * wall, depth - 2 * wall, height - floor) <= 0:
        raise ValueError("Dimensions de bac invalides")
    mesh = Mesh()
    outer = rounded_rectangle(width, depth, radius, segments)
    inner = rounded_rectangle(
        width - 2 * wall,
        depth - 2 * wall,
        max(0.5, radius - wall),
        segments,
    )
    outer_bottom = add_ring(mesh, outer, 0.0)
    outer_top = add_ring(mesh, outer, height)
    inner_bottom = add_ring(mesh, inner, floor)
    inner_top = add_ring(mesh, inner, height)
    outer_center = mesh.vertex((0.0, 0.0, 0.0))
    inner_center = mesh.vertex((0.0, 0.0, floor))
    count = len(outer)
    for index in range(count):
        following = (index + 1) % count
        mesh.triangle(outer_center, outer_bottom[following], outer_bottom[index])
        mesh.quad(
            outer_bottom[index],
            outer_bottom[following],
            outer_top[following],
            outer_top[index],
        )
        mesh.quad(
            outer_top[index],
            outer_top[following],
            inner_top[following],
            inner_top[index],
        )
        mesh.quad(
            inner_bottom[index],
            inner_top[index],
            inner_top[following],
            inner_bottom[following],
        )
        mesh.triangle(inner_center, inner_bottom[index], inner_bottom[following])
    return mesh


def make_cup_with_bottom_pocket(width, depth, height, wall, floor, pocket_depth, pocket_ledge, radius, segments):
    total_floor = floor + pocket_depth
    inner_width = width - 2 * wall
    inner_depth = depth - 2 * wall
    pocket_width = inner_width - 2 * pocket_ledge
    pocket_depth_xy = inner_depth - 2 * pocket_ledge
    if min(inner_width, inner_depth, pocket_width, pocket_depth_xy, floor, pocket_depth, height - total_floor) <= 0:
        raise ValueError("Dimensions de bac avec logement TPU invalides")
    mesh = Mesh()
    outer = rounded_rectangle(width, depth, radius, segments)
    inner = rounded_rectangle(
        inner_width,
        inner_depth,
        max(0.5, radius - wall),
        segments,
    )
    pocket = rounded_rectangle(
        pocket_width,
        pocket_depth_xy,
        max(0.5, radius - wall - pocket_ledge),
        segments,
    )
    outer_bottom = add_ring(mesh, outer, 0.0)
    outer_top = add_ring(mesh, outer, height)
    inner_floor = add_ring(mesh, inner, total_floor)
    inner_top = add_ring(mesh, inner, height)
    pocket_bottom = add_ring(mesh, pocket, floor)
    pocket_top = add_ring(mesh, pocket, total_floor)
    outer_center = mesh.vertex((0.0, 0.0, 0.0))
    pocket_center = mesh.vertex((0.0, 0.0, floor))
    count = len(outer)
    for index in range(count):
        following = (index + 1) % count
        mesh.triangle(outer_center, outer_bottom[following], outer_bottom[index])
        mesh.quad(
            outer_bottom[index],
            outer_bottom[following],
            outer_top[following],
            outer_top[index],
        )
        mesh.quad(
            outer_top[index],
            outer_top[following],
            inner_top[following],
            inner_top[index],
        )
        mesh.quad(
            inner_floor[index],
            inner_top[index],
            inner_top[following],
            inner_floor[following],
        )
        mesh.quad(
            inner_floor[index],
            inner_floor[following],
            pocket_top[following],
            pocket_top[index],
        )
        mesh.quad(
            pocket_bottom[index],
            pocket_top[index],
            pocket_top[following],
            pocket_bottom[following],
        )
        mesh.triangle(pocket_center, pocket_bottom[index], pocket_bottom[following])
    return mesh


def make_ring(width, depth, height, ring_width, radius, segments):
    if min(width - 2 * ring_width, depth - 2 * ring_width) <= 0:
        raise ValueError("Dimensions de gabarit invalides")
    mesh = Mesh()
    outer = rounded_rectangle(width, depth, radius, segments)
    inner = rounded_rectangle(
        width - 2 * ring_width,
        depth - 2 * ring_width,
        max(0.5, radius - ring_width),
        segments,
    )
    outer_bottom = add_ring(mesh, outer, 0.0)
    outer_top = add_ring(mesh, outer, height)
    inner_bottom = add_ring(mesh, inner, 0.0)
    inner_top = add_ring(mesh, inner, height)
    count = len(outer)
    for index in range(count):
        following = (index + 1) % count
        mesh.quad(
            outer_bottom[index],
            outer_bottom[following],
            outer_top[following],
            outer_top[index],
        )
        mesh.quad(
            inner_bottom[index],
            inner_top[index],
            inner_top[following],
            inner_bottom[following],
        )
        mesh.quad(
            outer_top[index],
            outer_top[following],
            inner_top[following],
            inner_top[index],
        )
        mesh.quad(
            outer_bottom[index],
            inner_bottom[index],
            inner_bottom[following],
            outer_bottom[following],
        )
    return mesh


def make_prism(width, depth, height, radius, segments, z0=0.0):
    mesh = Mesh()
    points = rounded_rectangle(width, depth, radius, segments)
    bottom = add_ring(mesh, points, z0)
    top = add_ring(mesh, points, z0 + height)
    bottom_center = mesh.vertex((0.0, 0.0, z0))
    top_center = mesh.vertex((0.0, 0.0, z0 + height))
    count = len(points)
    for index in range(count):
        following = (index + 1) % count
        mesh.triangle(bottom_center, bottom[following], bottom[index])
        mesh.triangle(top_center, top[index], top[following])
        mesh.quad(bottom[index], bottom[following], top[following], top[index])
    return mesh


def subtract(a, b):
    return tuple(x - y for x, y in zip(a, b))


def cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def normal_for(vertices, triangle):
    a, b, c = (vertices[index] for index in triangle)
    normal = cross(subtract(b, a), subtract(c, a))
    length = math.sqrt(dot(normal, normal))
    if length <= 1e-10:
        raise ValueError("Triangle dégénéré")
    return tuple(component / length for component in normal), length / 2.0


def validate_mesh(mesh):
    edges = Counter()
    directed = Counter()
    adjacency = defaultdict(set)
    volume = 0.0
    minimum_area = float("inf")
    for triangle in mesh.triangles:
        a, b, c = triangle
        _, area = normal_for(mesh.vertices, triangle)
        minimum_area = min(minimum_area, area)
        va, vb, vc = (mesh.vertices[index] for index in triangle)
        volume += dot(va, cross(vb, vc)) / 6.0
        for start, end in ((a, b), (b, c), (c, a)):
            edges[tuple(sorted((start, end)))] += 1
            directed[(start, end)] += 1
            adjacency[start].add(end)
            adjacency[end].add(start)
    unvisited = set(range(len(mesh.vertices)))
    components = 0
    while unvisited:
        components += 1
        stack = [unvisited.pop()]
        while stack:
            current = stack.pop()
            for neighbor in adjacency[current]:
                if neighbor in unvisited:
                    unvisited.remove(neighbor)
                    stack.append(neighbor)
    watertight = all(count == 2 for count in edges.values())
    oriented = all(
        count == 1 and directed.get((end, start)) == 1
        for (start, end), count in directed.items()
    )
    bounds = {
        "min": [min(vertex[axis] for vertex in mesh.vertices) for axis in range(3)],
        "max": [max(vertex[axis] for vertex in mesh.vertices) for axis in range(3)],
    }
    dimensions = [bounds["max"][axis] - bounds["min"][axis] for axis in range(3)]
    return {
        "vertices": len(mesh.vertices),
        "triangles": len(mesh.triangles),
        "watertight": watertight,
        "consistent_orientation": oriented,
        "connected_components": components,
        "positive_volume": volume > 0,
        "minimum_triangle_area_mm2": minimum_area,
        "volume_mm3": volume,
        "bounds_mm": bounds,
        "dimensions_mm": dimensions,
        "ok": watertight and oriented and components == 1 and volume > 0,
    }


def write_stl(path, mesh, name):
    path.parent.mkdir(parents=True, exist_ok=True)
    header = name.encode("ascii", "replace")[:80].ljust(80, b" ")
    with path.open("wb") as handle:
        handle.write(header)
        handle.write(struct.pack("<I", len(mesh.triangles)))
        for triangle in mesh.triangles:
            normal, _ = normal_for(mesh.vertices, triangle)
            values = list(normal)
            for index in triangle:
                values.extend(mesh.vertices[index])
            handle.write(struct.pack("<12fH", *values, 0))


def number(value):
    return f"{value:.3f}".rstrip("0").rstrip(".")


def tag(value):
    return number(value).replace(".", "p")
