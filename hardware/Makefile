PARTS = body partition face swatch fittest
STLS = $(addprefix stl/,$(addsuffix .stl,$(PARTS)))
SOURCES = params.scad body.scad partition.scad face.scad parts.scad

.PHONY: test stl

test:
	python3 -m unittest discover -s tests -v

stl: $(STLS)

stl/%.stl: $(SOURCES)
	mkdir -p stl
	openscad -o $@ --export-format asciistl -D 'part="$*"' parts.scad

.PHONY: image

image:
	mkdir -p images
	openscad -o images/enclosure.png --imgsize=1600,800 --camera=0,0,20,-25,30,0,330 --projection=p --colorscheme=Tomorrow render.scad
