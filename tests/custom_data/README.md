This config files (.xml) here are primarily used for testing the validity of <custom_data>.
It is required to test against the `template` project executable.
The basic format should be:

* in the first <cell_definition>, name it whatever you want, but assign its `ID="0"`
* define ALL <custom_data> variables and their initial values in the first <cell_definition>
* for other cell definitions, assign them sequential integers for `ID`, i.e., `ID="1"`, `ID="2"`, ...
* each new cell definition will inherit the <custom_data> variables and initial values from the first <cell_definition>
* if a new cell definition needs to provide a different initial value for a custom variable, only that variable and its initial value needs to be provided in <custom_data>
