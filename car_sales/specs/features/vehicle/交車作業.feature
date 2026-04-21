@ignore @command
Feature: 交車作業

  倉庫人員執行固定 5 項 PDI 交車前檢查，全部通過後方可完成交車。
  完成交車後車輛狀態更新為「已售出」，業務員銷售台數自動加 1。

  Background:
    Given 系統中存在 PDI 固定檢查清單：
      | item_code | item_name |
      | PDI001    | 引擎系統  |
      | PDI002    | 底盤系統  |
      | PDI003    | 電氣系統  |
      | PDI004    | 車身外觀  |
      | PDI005    | 內裝設備  |
    And 系統中存在以下銷售訂單：
      | order_id  | vehicle_vin  | customer | salesperson | status    |
      | SO2025001 | VIN001234567 | 張三     | EMP001      | confirmed |
    And 車輛「VIN001234567」狀態為「已預訂」

  Rule: 交車前需完成所有 PDI 項目，且全部通過
    Example: 完成所有 PDI 項目後可交車
      Given 倉庫人員「陳倉管」已登入
      When 倉庫人員為訂單「SO2025001」建立 PDI 紀錄
      And 設定所有 5 項 PDI 結果為「通過」
      Then PDI 狀態應為「全部通過」
      And 「完成交車」按鈕應可點擊

    Example: PDI 有任一項目未通過，不可交車
      Given 倉庫人員建立 PDI 紀錄
      When 設定「車身外觀」結果為「不通過」
      Then 系統應顯示「PDI 尚有項目未通過，無法交車」
      And 「完成交車」按鈕應為禁用狀態

    Example: 未建立 PDI 紀錄不可交車
      Given 訂單「SO2025001」尚未建立 PDI 紀錄
      When 倉庫人員嘗試點擊「完成交車」
      Then 系統應顯示錯誤「請先完成 PDI 交車前檢查」

  Rule: 完成交車後更新所有相關狀態
    Example: 交車完成流程
      Given 訂單「SO2025001」的 PDI 狀態為「全部通過」
      When 倉庫人員點擊「完成交車」
      And 輸入實際交車日期「2025-02-10」
      Then 車輛「VIN001234567」狀態應變更為「已售出」
      And 銷售訂單「SO2025001」狀態應變更為「已交車」
      And 業務員「EMP001」的 2025 年 2 月銷售台數應加 1
