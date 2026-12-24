// =============================================================================
// Power Query (M) — Solar EPC P2P Star Schema ETL Script
// Import each CSV from data/model/ in Power BI Desktop -> Transform Data
// =============================================================================

// 1. dim_vendor (Cleaned & deduplicated billing state per vendor)
let
    Source = Csv.Document(File.Contents("PATH_TO_REPO\data\model\dim_vendor.csv"), [Delimiter=",", Columns=5, Encoding=65001, QuoteStyle=QuoteStyle.None]),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    ChangedTypes = Table.TransformColumnTypes(PromotedHeaders, {
        {"vendor_code", type text},
        {"vendor_name", type text},
        {"vendor_group", type text},
        {"state", type text},
        {"payment_terms", type text}
    }),
    Trimmed = Table.TransformColumns(ChangedTypes, {{"vendor_name", Text.Trim, type text}, {"state", Text.Proper, type text}}),
    Deduplicated = Table.Distinct(Trimmed, {"vendor_code"})
in
    Deduplicated;

// 2. dim_date (Auto-generated Calendar Table — Indian Fiscal Year Apr-Mar)
let
    StartDate = #date(2025, 1, 1),
    EndDate = #date(2026, 12, 31),
    NumberOfDays = Duration.Days(EndDate - StartDate) + 1,
    Dates = List.Dates(StartDate, NumberOfDays, #duration(1, 0, 0, 0)),
    ToTable = Table.FromList(Dates, Splitter.SplitByNothing(), {"Date"}),
    TypedDate = Table.TransformColumnTypes(ToTable, {{"Date", type date}}),
    AddYear = Table.AddColumn(TypedDate, "Year", each Date.Year([Date]), Int64.Type),
    AddMonthNo = Table.AddColumn(AddYear, "MonthNo", each Date.Month([Date]), Int64.Type),
    AddMonth = Table.AddColumn(AddMonthNo, "Month", each Date.ToText([Date], "MMM"), type text),
    AddYearMonth = Table.AddColumn(AddMonth, "YearMonth", each Date.ToText([Date], "yyyy-MM"), type text),
    AddFY = Table.AddColumn(AddYearMonth, "FiscalYear", each "FY" & Text.From(if Date.Month([Date]) >= 4 then Date.Year([Date]) + 1 else Date.Year([Date])), type text),
    AddQuarter = Table.AddColumn(AddFY, "Quarter", each "Q" & Text.From(Date.QuarterOfYear([Date])), type text)
in
    AddQuarter;

// 3. fact_p2p_lines (Typed dates, quantities & INR line totals)
let
    Source = Csv.Document(File.Contents("PATH_TO_REPO\data\model\fact_p2p_lines.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.None]),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    ChangedTypes = Table.TransformColumnTypes(PromotedHeaders, {
        {"po_number", type text},
        {"po_date", type date},
        {"promised_date", type date},
        {"grn_date", type date},
        {"invoice_date", type date},
        {"payment_date", type date},
        {"vendor_code", type text},
        {"item_code", type text},
        {"project_code", type text},
        {"buyer", type text},
        {"po_status", type text},
        {"po_qty", type number},
        {"pending_qty", type number},
        {"unit_price_inr", type number},
        {"line_total_inr", type number},
        {"paid_amount_inr", type number},
        {"boq_to_po_days", Int64.Type},
        {"po_to_grn_days", Int64.Type},
        {"grn_to_inv_days", Int64.Type},
        {"inv_to_pmt_days", Int64.Type},
        {"delay_days", Int64.Type}
    })
in
    ChangedTypes;
