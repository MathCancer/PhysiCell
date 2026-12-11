This directory contains some sample .xml models that illustrate 
two different types of tests that can be performed on them.

1) Use a Python script to validate that each cell_definition defines the same
set of custom_data variables. This is critical, otherwise it is possible to generate invalid output data.

```
$ python ../../beta/check_custom_data.py template_orig.xml         
template_orig.xml: OK (1 cell definitions, 1 custom_data variables: sample; does not use parent_type)

$ python ../../beta/check_custom_data.py template_hier_valid1.xml 
template_hier_valid1.xml: OK (2 cell definitions, 1 custom_data variables: sample; parent_type used by: ctype1)

$ python ../../beta/check_custom_data.py template_hier_invalid1.xml 
template_hier_invalid1.xml: MISMATCH (parent_type used by: ctype1) - every <cell_definition> must define the same <custom_data> variables.
  Comparing the variables after parent_type inheritance against the first cell definition ("default"):
  cell definition "ctype1":
    extra:   sample2
```

2) Use 'xmllint' (assumes it is installed) to validate a model against a rather strict schema. 
The current schema should be considered a draft. It will evolve as a PhysiCell model definition evolves. It defines all the elements (mandatory and optional) of a "complete" (and "flat") PhysiCell model.

```
$ xmllint --noout --schema ../../beta/schema.xsd template_orig.xml
template_orig.xml validates

$ xmllint --noout --schema ../../beta/schema.xsd template_hier_valid1.xml  
template_hier_valid1.xml:228: Schemas validity error : Element 'phenotype': Missing child element(s). Expected is one of ( death, volume, mechanics, motility, secretion, cell_interactions, cell_transformations, cell_integrity ).
template_hier_valid1.xml fails to validate

$ xmllint --noout --schema ../../beta/schema.xsd template_hier_valid1_flat.xml
template_hier_valid1_flat.xml validates
```
