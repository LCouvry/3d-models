$fn = 48;
wall = 2.4;
floor_thickness = 2.4;
corner_radius = 6;
part = "bac_220x140_h60";

module rounded_rect_2d(w, d, r) {
  radius = max(0.1, min(r, min(w / 2 - 0.1, d / 2 - 0.1)));
  offset(r = radius) square([w - 2 * radius, d - 2 * radius], center = true);
}

module rounded_prism(w, d, h, r) {
  linear_extrude(height = h, convexity = 10) rounded_rect_2d(w, d, r);
}

module bin(w, d, h) {
  difference() {
    rounded_prism(w, d, h, corner_radius);
    translate([0, 0, floor_thickness])
      linear_extrude(height = h - floor_thickness + 0.2)
        rounded_rect_2d(w - 2 * wall, d - 2 * wall, max(0.5, corner_radius - wall));
  }
}

module ring_print(w, d, h, ring_width) {
  difference() {
    rounded_prism(w, d, h, corner_radius);
    translate([0, 0, -0.1])
      linear_extrude(height = h + 0.2)
        rounded_rect_2d(w - 2 * ring_width, d - 2 * ring_width, max(0.5, corner_radius - ring_width));
  }
}

if (part == "bac_220x140_h40") {
  bin(220, 140, 40);
} else if (part == "bac_220x140_h60") {
  bin(220, 140, 60);
} else if (part == "bac_220x140_h90") {
  bin(220, 140, 90);
} else if (part == "bac_220x70_h40") {
  bin(220, 70, 40);
} else if (part == "bac_220x70_h60") {
  bin(220, 70, 60);
} else if (part == "bac_140x140_h40") {
  bin(140, 140, 40);
} else if (part == "bac_140x140_h60") {
  bin(140, 140, 60);
} else if (part == "bac_140x140_h80") {
  bin(140, 140, 80);
} else if (part == "bac_120x140_h40") {
  bin(120, 140, 40);
} else if (part == "bac_120x140_h60") {
  bin(120, 140, 60);
} else if (part == "bac_120x70_h40") {
  bin(120, 70, 40);
} else if (part == "bac_120x70_h60") {
  bin(120, 70, 60);
} else if (part == "bac_70x70_h35") {
  bin(70, 70, 35);
} else if (part == "bac_70x70_h50") {
  bin(70, 70, 50);
} else if (part == "bac_220x160_h60") {
  bin(220, 160, 60);
} else if (part == "bac_140x160_h60") {
  bin(140, 160, 60);
} else if (part == "bac_143x160_h40") {
  bin(143, 160, 40);
} else if (part == "bac_220x160_h90") {
  bin(220, 160, 90);
} else if (part == "bac_140x160_h80") {
  bin(140, 160, 80);
} else if (part == "bac_143x160_h60") {
  bin(143, 160, 60);
} else if (part == "bac_109x160_h60") {
  bin(109, 160, 60);
} else if (part == "bac_109x160_h90") {
  bin(109, 160, 90);
} else if (part == "bac_70p5x160_h40") {
  bin(70.5, 160, 40);
} else if (part == "bac_70p5x160_h60") {
  bin(70.5, 160, 60);
} else if (part == "bac_69x160_h60") {
  bin(69, 160, 60);
} else if (part == "bac_69x160_h80") {
  bin(69, 160, 80);
} else if (part == "gabarit_220x160") {
  ring_print(220, 160, 3, 3);
} else if (part == "gabarit_220x140") {
  ring_print(220, 140, 3, 3);
} else if (part == "gabarit_220x70") {
  ring_print(220, 70, 3, 3);
} else if (part == "gabarit_143x160") {
  ring_print(143, 160, 3, 3);
} else if (part == "gabarit_140x160") {
  ring_print(140, 160, 3, 3);
} else if (part == "gabarit_140x140") {
  ring_print(140, 140, 3, 3);
} else if (part == "gabarit_120x140") {
  ring_print(120, 140, 3, 3);
} else if (part == "gabarit_120x70") {
  ring_print(120, 70, 3, 3);
} else if (part == "gabarit_109x160") {
  ring_print(109, 160, 3, 3);
} else if (part == "gabarit_70p5x160") {
  ring_print(70.5, 160, 3, 3);
} else if (part == "gabarit_70x70") {
  ring_print(70, 70, 3, 3);
} else if (part == "gabarit_69x160") {
  ring_print(69, 160, 3, 3);
}
