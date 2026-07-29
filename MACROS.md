# Adding a VBA macro to this workbook

`openpyxl` (used by `export_excel.py`) can write formulas and formatting, but it
cannot author VBA macros — that's a genuine library limitation, not a shortcut.
To add a literal macro, do this once, by hand, after generating the workbook:

1. Open the generated `.xlsx` in Excel.
2. **Save As** → choose **Excel Macro-Enabled Workbook (.xlsm)**.
3. Go to **Developer → Visual Basic** (enable the Developer tab first if you
   don't see it: File → Options → Customize Ribbon → check "Developer").
4. Insert a new Module and paste a macro like this one, which re-sorts the
   Detail tab by variance and jumps to the Summary tab — useful as a
   "Refresh View" button:

```vb
Sub RefreshView()
    Dim wsDetail As Worksheet
    Set wsDetail = ThisWorkbook.Sheets("Detail")

    ' Re-sort Detail by the variance column, largest first
    wsDetail.Sort.SortFields.Clear
    wsDetail.Sort.SortFields.Add Key:=wsDetail.Range("G2:G" & wsDetail.Cells(wsDetail.Rows.Count, "A").End(xlUp).Row), _
        SortOn:=xlSortOnValues, Order:=xlDescending
    With wsDetail.Sort
        .SetRange wsDetail.Range("A1:J" & wsDetail.Cells(wsDetail.Rows.Count, "A").End(xlUp).Row)
        .Header = xlYes
        .Apply
    End With

    ThisWorkbook.Sheets("Summary").Activate
    MsgBox "View refreshed."
End Sub
```

5. Back on the worksheet, **Insert → Shape** (or Form Control Button),
   right-click it → **Assign Macro** → pick `RefreshView`.
6. Save the `.xlsm`.

Adjust the column letters/sheet names to match whichever tab and column you
actually want to re-sort — check the tab you generated before copying this in,
since column positions shift if you add/remove fields.
