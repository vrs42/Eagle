SCH	= FPP12A-AE-draft.sch FPP12A-AB-draft.sch FPP12-N-draft.sch
SCR	= $(SCH:draft.sch=backplane.scr)
PDF	= $(SCH:.sch=.pdf)
CSV	= $(SCH:.sch=.csv)
XLS	= $(SCH:.sch=.xls)

all:	$(SCH) $(SCR) $(PDF) $(CSV) $(XLS)

%.pdf:	%.sch
	@echo Run Eagle to regenerate $@

%.xls:	%.csv
	@echo Run Calc to regenerate $@

%.csv:	%.sch
	net2csv $< >$@

FPP12-N-draft.sch: fpp/n/merge/FPP12-N-draft.sch
	cp $< $@

FPP12A-AE-draft.sch: fpp/a/epm/merge/FPP12A-AE-draft.sch
	cp $< $@

FPP12A-AB-draft.sch:: fpp/a/ab/merge/FPP12A-AB-draft.sch
	cp $< $@

FPP12A-AB-draft.sch:: fpp/a/merge/FPP12A-AB-draft.sch
	cp $< $@

FPP12-N-backplane.scr: fpp/n/merge/FPP12-N-backplane.scr
	cp $< $@

FPP12A-AB-backplane.scr: fpp/a/ab/merge/FPP12A-AB-backplane.scr
	cp $< $@

FPP12A-AE-backplane.scr: fpp/a/ab/merge/FPP12A-AE-backplane.scr
	cp $< $@

