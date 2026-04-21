@ignore @command
Feature: 建立銷售訂單

  報價單核准後，業務員可將報價單轉換為正式銷售訂單，
  車輛狀態同步鎖定為「已預訂」，記錄付款方式。

  Background:
    Given 系統中存在以下已核准報價單：
      | quotation_id | vehicle_vin  | customer | sale_price | status   |
      | Q2025001     | VIN001234567 | 張三     | 960000     | approved |
    And 車輛「VIN001234567」狀態為「在庫」

  Rule: 核准的報價單可轉換為銷售訂單
    Example: 成功建立銷售訂單
      Given 業務員「王小明」已登入
      When 業務員點擊報價單「Q2025001」的「確認訂單」按鈕
      And 選擇付款方式「銀行貸款」
      Then 系統應建立銷售訂單
      And 銷售訂單狀態應為「已確認」
      And 車輛「VIN001234567」狀態應立即變更為「已預訂」
      And 報價單「Q2025001」狀態應變更為「已轉訂單」

  Rule: 車輛被預訂後其他業務員無法再次報價
    Example: 已預訂車輛不可重複報價
      Given 車輛「VIN001234567」狀態為「已預訂」
      When 其他業務員嘗試對「VIN001234567」建立新報價單
      Then 系統應顯示錯誤「此車輛已預訂，無法建立報價單」

  Rule: 銷售訂單記錄付款方式
    Example: 記錄現金付款
      Given 業務員確認訂單
      When 選擇付款方式「現金」
      Then 銷售訂單應記錄付款方式為「現金」

    Example: 記錄銀行貸款
      Given 業務員確認訂單
      When 選擇付款方式「銀行貸款」
      Then 銷售訂單應記錄付款方式為「銀行貸款」

  Rule: 只有核准狀態的報價單可確認訂單
    Example: 草稿報價單不可直接確認
      Given 報價單狀態為「草稿」
      When 業務員嘗試點擊「確認訂單」
      Then 系統應顯示錯誤「請先提交報價單並取得主管核准」
