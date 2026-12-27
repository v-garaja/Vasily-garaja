* Independent SPSS illustration. Open the sample CSV first with variable names.
* Use a fresh session with the imported data active. Only change a named copy.
DATASET NAME SourceSurvey.
DATASET COPY ChannelRows.
DATASET ACTIVATE ChannelRows.
SELECT IF (visited = 1).
VARSTOCASES
 /MAKE selected FROM search store friend
 /INDEX=channel(3)
 /KEEP=id age area
 /NULL=KEEP.
VALUE LABELS channel 1 'Search' 2 'Store' 3 'Friend'.
CROSSTABS /TABLES=channel BY selected /CELLS=COUNT ROW.
DATASET ACTIVATE SourceSurvey.
