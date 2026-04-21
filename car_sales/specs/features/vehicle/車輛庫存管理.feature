Feature: 車輛庫存管理

  系統管理所有車輛的基本資料與庫存狀態，區分新車（國產 / 進口）與二手車，
  每輛車以 VIN 作為唯一識別碼。進口車記錄到貨日期與完稅成本（手動填入）。

  Background:
    Given 系統中存在以下車輛：
      | vin          | brand  | model     | year | color | cost    | list_price | vehicle_type | source   | status   |
      | VIN001234567 | Toyota | Camry 2.5 | 2025 | 白    | 850000  | 980000     | new          | domestic | in_stock |
      | VIN001234568 | BMW    | 520i      | 2025 | 黑    | 1800000 | 2200000    | new          | imported | in_stock |

  Rule: 每輛車必須有唯一的 VIN
    Example: 重複 VIN 應被拒絕
      Given 系統中已存在 VIN「VIN001234567」
      When 倉庫人員嘗試建立相同 VIN 的車輛記錄
      Then 系統應顯示錯誤「VIN 已存在，無法重複建立」

  Rule: 進口車需記錄到貨日期與完稅成本
    Example: 進口車入庫填寫關務資訊
      Given 倉庫人員建立進口車輛記錄
      When 車輛來源設為「進口」
      Then 系統應要求填寫「原產地」「到貨日期」「完稅總成本」
      And 完稅總成本由使用者手動填入（不自動計算）

    Example: 國產車入庫無需關務資訊
      Given 倉庫人員建立國產車輛記錄
      When 車輛來源設為「國產」
      Then 系統不顯示關務資訊欄位

  Rule: 車輛狀態依業務流程自動流轉
    Example: 建立銷售訂單後車輛變「已預訂」
      Given 車輛「VIN001234567」狀態為「在庫」
      When 業務員建立銷售訂單並確認
      Then 車輛狀態應變更為「已預訂」

    Example: 完成交車後車輛變「已售出」
      Given 車輛「VIN001234567」狀態為「已預訂」
      When 完成交車
      Then 車輛狀態應變更為「已售出」

  Rule: 倉庫人員可直接上架車輛，無需審批
    Example: 成功上架車輛
      Given 車輛「VIN001234568」狀態為「在庫」
      And 倉庫人員已填入售價「2200000」
      When 倉庫人員點擊「上架」
      Then 車輛狀態應變更為「在庫可售」
      And 業務員可看到此車輛並建立報價單
