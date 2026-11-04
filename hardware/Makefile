PARTS = body partition face swatch
STLS = $(addprefix stl/,$(addsuffix .stl,$(PARTS)))
SOURCES = params.scad body.scad partition.scad face.scad parts.scad

.PHONY: test stl

test:
	python3 -m unittest discover -s tests -v

stl: $(STLS)

stl/%.stl: $(SOURCES)
	mkdir -p stl
	openscad -o $@ --export-format asciistl -D 'part="$*"' parts.scad
