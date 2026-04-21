@ignore @command
Feature: 二手車管理

  系統支援二手車的收購評估（固定 5 項清單）、車況等級評定（A/B/C/D）、
  定價（主管審核）、上架與銷售，共用 car.vehicle 模型以 vehicle_type 區分。

  Background:
    Given 系統中存在 PDI 評估固定清單：
      | item_code | item_name |
      | EVL001    | 引擎系統  |
      | EVL002    | 底盤系統  |
      | EVL003    | 外觀車身  |
      | EVL004    | 內裝設備  |
      | EVL005    | 電氣系統  |
    And 系統中存在以下評估人員：
      | name   | employee_id | role      |
      | 林評估 | EVL001      | appraiser |
    And 系統中存在以下業務員：
      | name   | employee_id |
      | 王小明 | EMP001      |
    And 系統中存在以下主管：
      | name   | employee_id | role          |
      | 李經理 | MGR001      | sales_manager |

  Rule: 評估人員可建立二手車評估報告（固定 5 項清單 + 車況等級）
    Example: 建立完整評估報告
      Given 評估人員「林評估」已登入
      When 建立二手車評估報告
      And 填寫車輛資訊：VIN「USED001234」、品牌「Honda」、型號「CR-V」、年份「2020」
      And 填寫里程「85000 km」
      And 填寫所有評估項目結果（引擎/底盤/外觀/內裝/電氣）
      And 評定車況等級「B」（良好）
      Then 系統應建立評估報告，狀態為「已評估」

    Example: 車況等級定義
      Given 評估系統
      Then 車況等級應定義為：
        | 等級 | 說明       |
        | A    | 極佳，近新車狀態 |
        | B    | 良好，一般使用痕跡 |
        | C    | 普通，有明顯磨損 |
        | D    | 需修繕，有損傷 |

  Rule: 業務員可依評估報告建立收購報價（手動輸入）
    Example: 建立收購報價
      Given 評估報告「EVAL001」已完成，車況等級「B」
      When 業務員「王小明」建立收購報價
      And 手動輸入收購價格「280000」
      Then 系統應建立收購報價記錄，紀錄收購價格與評估結果

    Example: 客戶接受收購報價，建立二手車主檔
      Given 業務員已提出收購報價「280000」
      When 客戶接受報價
      Then 系統應建立車輛記錄：vehicle_type = 'used'
      And 記錄：里程「85000 km」、車況等級「B」、收購成本「280000」

    Example: 客戶拒絕收購報價，記錄結果
      Given 業務員已提出收購報價「280000」
      When 客戶不接受報價
      Then 系統應記錄「收購失敗」並可填寫失敗原因

  Rule: 二手車定價需主管審核後方可上架
    Example: 主管審核並上架二手車
      Given 二手車「USED001234」已建立車輛主檔，收購成本「280000」
      When 主管「李經理」設定零售售價「380000」
      And 點擊「核准上架」
      Then 車輛狀態應變更為「在庫」
      And 業務員可看到此二手車並建立報價單

  Rule: 二手車上架後可進入銷售流程
    Example: 二手車可供業務員報價
      Given 二手車「USED001234」已上架，狀態為「在庫」
      When 業務員建立報價單並選擇車輛「USED001234」
      Then 系統應允許建立報價單
      And 報價單應顯示車輛類型「二手車」
      And 成本欄位應顯示收購成本「280000」
