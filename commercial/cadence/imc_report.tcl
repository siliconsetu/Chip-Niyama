# IMC: load one Xcelium coverage run and print the summary (Lab 5, Cadence flow). Not yet run: needs the IMC that matches Xcelium.
# ./cn replaces @RUN@ with the coverage run folder.
load -run @RUN@
report -summary -inst -metrics block:expression:fsm:toggle -all -out @OUT@
exit
