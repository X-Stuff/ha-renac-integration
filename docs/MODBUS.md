# RENAC N3 HV Modbus protocol

Two vendor documents, transcribed. Neither PDF is in this repo.

| Document | File | Pages | Date |
|---|---|---|---|
| **V0.36** | `N3 HV Modbus Protocol V0.36.pdf` | 29, Chinese and English | its change log ends 2025-07-02 |
| V1.00 | `1708888016361-n3-hv-modbus-protocol-v1.00.pdf` | 17, English | the file name's time stamp is 2024-02-25 |

**V0.36 is the newer document, despite its number.** Its version line is also the
one this unit reports: protocol version 0.39 (register 10181). Part A follows
V0.36; where V1.00 says something else, Part A says so (A.6). V1.00 adds nothing
that V0.36 lacks.

This file has two parts:

- **Part A**, sections A.1–A.6 and the transcription notes: the vendor documents,
  a faithful dump — names, types, units, gains, addresses, quantities and scopes
  exactly as printed. Where the Chinese column says more than the English one,
  its translation is given and marked *(Chinese)*. Nothing found later is
  written into it.
- **Part B**, sections 4–9: what this unit answers, what Renac's web page shows,
  and what we found or guessed about the registers, those no document lists
  included. Every statement there is labelled measured, confirmed or guess
  (section 4).

How the app and the cloud talk to the module — framing, the `AA 55` handshake,
the BLE path, the first capture analysis — is in [PROTOCOL.md](PROTOCOL.md).

Addresses are plain register numbers. The documents use no `4xxxx` convention
and no `-1` offset.

---

# Part A — the vendor documents

## A.1 Data types

| Name | Description |
|---|---|
| U16 | Unsigned integer (16 bits) |
| U32 | Unsigned integer (32 bits) |
| I16 | Signed integer (16 bits) |
| I32 | Signed integer (32 bits) |
| STR | Character string |
| Bitfield16 | 16-bit data expressed by bit |
| Bitfield32 | 32-bit data expressed by bit |
| N/A | Not applicable |
| RO | Data that is readable only |
| RW | Data that is readable and writable |
| WO | Data that is writable only |

## A.2 Function codes

| Function Code | Meaning | Remarks |
|---|---|---|
| `0x03` | Read registers. | Continuously reads a single register or multiple registers. |
| `0x06` | Write a single register. | Writes into a single register. |
| `0x10` | Write multiple registers. | Continuously writes into multiple registers. |
| `0x41` | Read File Record | Continuously read one or several records from a specified file. |

`0x41` is in V0.36 only. Neither document has the vendor function `0x65`.

## A.3 ADU of `0x41`, Read File Record

| Request | Bytes | Example | Response | Bytes | Example | Error | Bytes | Example |
|---|---|---|---|---|---|---|---|---|
| address | 1 | `0x01` | address | 1 | `0x01` | address | 1 | `0x01` |
| function code | 1 | `0x41` | function code | 1 | `0x41` | error code | 1 | `0xC1` = `0x41` + `0x80` |
| File name | 3 | 240925 | Bytes number | 1 | Record 1~N | Exception Code | 1 | 01, 02, 03 or 04 |
| Starting record number | 2 | 1~289 | Record 1 | 62 | *** | CRC | 2 | *** |
| Number of records | 1 | 1~4 | Record 2 | 62 | *** | | | |
| CRC | 2 | *** | Record 3 | 62 | *** | | | |
| | | | Record N | 62 | *** | | | |
| | | | CRC | 2 | *** | | | |

> Note: According to the definition of the file data record reference group, a
> data record has a total of 62 bytes, so a maximum of 4 data records can be read
> at once. When the number of unread records in the file is less than the number
> to be read, the lower computer responds with the actual data length and data
> in the ADU, and the upper computer determines that the file data record
> reading is complete based on this.

**The document does not say what a record holds, nor how the file name is
encoded.** Part B, guess G12.

## A.4 Register definition

### A.4.1 Identity — 10000–10175 (STR)

All `RO`, type `STR`, unit `N/A`, gain `1`, quantity `16`.
Scope for every row: **ASCII, left-justified**.

| Address | Signal Name |
|---|---|
| 10000 | Model |
| 10016 | Inverter SN |
| 10032 | Bms Master SN |
| 10048 | Bms Slave1 SN |
| 10064 | Bms Slave2 SN |
| 10080 | Bms Slave3 SN |
| 10096 | Bms Slave4 SN |
| 10112 | Bms Slave5 SN |
| 10128 | Bms Slave6 SN |
| 10144 | Bms Slave7 SN |
| 10160 | Bms Slave8 SN |

### A.4.2 Versions and model type — 10176–10199

All `RO`, unit `N/A`, gain `1`. Rows marked **V0.36** are not in V1.00.

| Address | Signal Name | Type | Qty | Scope |
|---|---|---|---|---|
| 10176 | Inverter Master Ver *(Chinese: master DSP)* | U16 | 1 | For example, value 100 represents version 1.00 (all of 10176–10182) |
| 10177 | Inverter Slave Ver *(Chinese: slave DSP)* | U16 | 1 | |
| 10178 | Inverter Hmi Ver *(Chinese: ARM)* | U16 | 1 | |
| 10179 | Bms Master Ver | U16 | 1 | |
| 10180 | Bms Slave Ver | U16 | 1 | |
| 10181 | Protocol Ver | U16 | 1 | |
| 10182 | Hmi Boot Ver *(Chinese: ARM bootloader)* | U16 | 1 | |
| 10183 | Model Type **V0.36** | U16 | 1 | 0: N3-HV *(Chinese: "0 or no response")*; 1: N3-HB |
| 10184 | Bms Hardware Ver **V0.36** | U16 | 1 | 000-255: 100 means 1.00 |
| 10185 | Bms Protocol Ver **V0.36** | U16 | 1 | 000-255: 100 means 1.00 |
| 10186 | RSV **V0.36** | STR | 14 | |

### A.4.3 Self-test results — 10200–10215

All `RO`, `U16`, quantity `1`.

| Address | Signal Name | Unit | Gain |
|---|---|---|---|
| 10200 | Self-Test Result OVP1 | V | 10 |
| 10201 | Self-Test Result OVP1 Time | mS | 1 |
| 10202 | Self-Test Result OVP2 | V | 10 |
| 10203 | Self-Test Result OVP2 Time | mS | 1 |
| 10204 | Self-Test Result UVP1 | V | 10 |
| 10205 | Self-Test Result UVP1 Time | mS | 1 |
| 10206 | Self-Test Result UVP2 | V | 10 |
| 10207 | Self-Test Result UVP2 Time | mS | 1 |
| 10208 | Self-Test Result OFP1 | Hz | 100 |
| 10209 | Self-Test Result OFP1 Time | mS | 1 |
| 10210 | Self-Test Result OFP2 | Hz | 100 |
| 10211 | Self-Test Result OFP2 Time | mS | 1 |
| 10212 | Self-Test Result UFP1 | Hz | 100 |
| 10213 | Self-Test Result UFP1 Time | mS | 1 |
| 10214 | Self-Test Result UFP2 | Hz | 100 |
| 10215 | Self-Test Result UFP2 Time | mS | 1 |

The Chinese names say OVP/UVP/OFP/UFP 1 and 2 are the level 1 and level 2
over/under voltage and frequency protections.

### A.4.4 Live values — 11000–11123

All `RO`, quantity `1` unless noted.

#### PV input — 11000–11015

| Address | Signal Name | Type | Unit | Gain |
|---|---|---|---|---|
| 11000 | PV1 voltage | I16 | V | 10 |
| 11001 | PV1 current | I16 | A | 10 |
| 11002 | PV1 power | I16 | W | 1 |
| 11003 | PV2 voltage | I16 | V | 10 |
| 11004 | PV2 current | I16 | A | 10 |
| 11005 | PV2 power | I16 | W | 1 |
| 11006~11015 | **Reserved** (quantity 10; no type, unit or gain given) | | | |

#### Temperatures — 11016–11019

All `I16`, unit `℃`, gain `10`, quantity `1`.

| Address | Signal Name |
|---|---|
| 11016 | Internal temperature |
| 11017 | Charger temperature |
| 11018 | Boost temperature |
| 11019 | Inverter temperature |

#### Battery and BMS — 11020–11057

| Address | Signal Name | Type | Unit | Gain | Scope |
|---|---|---|---|---|---|
| 11020 | Battery voltage | I16 | V | 10 | |
| 11021 | Battery current | I16 | A | 10 | |
| 11022 | Battery power | I16 | W | 1 | |
| 11023 | BMS-voltage | I16 | V | 10 | |
| 11024 | BMS-current | I16 | A | 10 | |
| 11025 | BMS-temp | I16 | ℃ | 10 | |
| 11026 | BMS-SOC | U16 | N/A | 1 | |
| 11027 | BMS-SOH | U16 | N/A | 1 | |
| 11028 | BMS-ChargeCutoffVoltage | I16 | V | 10 | |
| 11029 | BMS-DischargeCutoffVoltage | I16 | V | 10 | |
| 11030 | BMS-MaxChargeCurrent | I16 | A | 10 | |
| 11031 | BMS-MaxDischargeCurrent | I16 | A | 10 | |
| 11032 | BMS-MaxCellVoltage | I16 | V | 1000 | |
| 11033 | BMS-MinCellVoltage | I16 | V | 1000 | |
| 11034 | BMS-MaxCellVoltageNo | U16 | N/A | 1 | |
| 11035 | BMS-MinCellVoltageNo | U16 | N/A | 1 | |
| 11036 | BMS-MaxCellTemp | I16 | ℃ | 10 | |
| 11037 | BMS-MinCellTemp | I16 | ℃ | 10 | |
| 11038 | BMS-MaxCellTempNo | U16 | N/A | 1 | |
| 11039 | BMS-MinCellTempNo | U16 | N/A | 1 | |
| 11040 | BMS-BasicStatus | Bitfield16 | N/A | 1 | see below |
| 11041 | BMS-Cycletime | U16 | N/A | 1 | |
| 11042 | BMS-MaxModuleVoltage | I16 | V | 10 | |
| 11043 | BMS-MinModuleVoltage | I16 | V | 10 | |
| 11044 | BMS-MaxModuleVoltageNo | U16 | N/A | 1 | |
| 11045 | BMS-MinModuleVoltageNo | U16 | N/A | 1 | |
| 11046 | BMS-MaxModuleTemp | I16 | ℃ | 10 | |
| 11047 | BMS-MinModuleTemp | I16 | ℃ | 10 | |
| 11048 | BMS-MaxModuleTempNo | U16 | N/A | 1 | |
| 11049 | BMS-MinModuleTempNo | U16 | N/A | 1 | |
| 11050 | Forbid Charge Flag | U16 | N/A | 1 | |
| 11051 | Forbid Discharge Flag | U16 | N/A | 1 | |
| 11052 | Total Cell No | U16 | N/A | 1 | |
| 11053 | Module No | U16 | N/A | 1 | |
| 11054 | Cell No Per Module | U16 | N/A | 1 | |
| 11055 | Voltage level *(Chinese: nominal voltage)* | U16 | V | 1 | |
| 11056 | AH number | U16 | AH | 1 | |
| 11057 | Inverter state | U16 | N/A | 1 | see below |

**11040 BMS-BasicStatus (Bitfield16)**

| Bits | Meaning |
|---|---|
| Bit15–Bit5 | Reserve |
| Bit4 | 0 = Null; 1 = Balance charge request |
| Bit3 | 0 = Null; 1 = Forced charge request |
| Bit2–Bit0 | 0: Sleep, 1: Charge, 2: Discharge, 3: Idle, 4~7: Reserve |

**11057 Inverter state**

| Value | State | Value | State |
|---|---|---|---|
| 0 | Wait | 6 | Update |
| 1 | Check | 7 | EpsCheck |
| 2 | Normal | 8 | Eps |
| 3 | Standby | 9 | SelfTest |
| 4 | Fault | 10 | Idle |
| 5 | Permanent | | |

#### Connection state — 11058–11059

Both `RO`, `U16`, `N/A`, gain `1`, quantity `1`. Scope: **0: NG, 1: OK**.

| Address | Signal Name |
|---|---|
| 11058 | BMS connect state |
| 11059 | Meter1 connect state |

#### Faults — 11060–11075

All `RO`, `Bitfield16`, `N/A`, gain `1`, quantity `1`. Scope of Fault 1:
**Refer to Table 1** (A.5.1).

| Address | Signal | Address | Signal |
|---|---|---|---|
| 11060 | Fault 1 | 11068 | Fault 9 |
| 11061 | Fault 2 | 11069 | Fault 10 |
| 11062 | Fault 3 | 11070 | Fault 11 |
| 11063 | Fault 4 | 11071 | Fault 12 |
| 11064 | Fault 5 | 11072 | Fault 13 |
| 11065 | Fault 6 | 11073 | Fault 14 |
| 11066 | Fault 7 | 11074 | Fault 15 |
| 11067 | Fault 8 | 11075 | Fault 16 |

#### Grid, inverter, EPS, meters, load — 11076–11113

| Address | Signal Name | Type | Unit | Gain |
|---|---|---|---|---|
| 11076 | Grid-R Voltage | U16 | V | 10 |
| 11077 | Grid-S Voltage | U16 | V | 10 |
| 11078 | Grid-T Voltage | U16 | V | 10 |
| 11079 | Inv-R Current | I16 | A | 10 |
| 11080 | Inv-S Current | I16 | A | 10 |
| 11081 | Inv-T Current | I16 | A | 10 |
| 11082 | Inv-R Power | I16 | W | 1 |
| 11083 | Inv-S Power | I16 | W | 1 |
| 11084 | Inv-T Power | I16 | W | 1 |
| 11085 | Grid-R Frequency | U16 | Hz | 100 |
| 11086 | Grid-S Frequency | U16 | Hz | 100 |
| 11087 | Grid-T Frequency | U16 | Hz | 100 |
| 11088 | Eps-R Voltage | U16 | V | 10 |
| 11089 | Eps-S Voltage | U16 | V | 10 |
| 11090 | Eps-T Voltage | U16 | V | 10 |
| 11091 | Eps-R Current | I16 | A | 10 |
| 11092 | Eps-S Current | I16 | A | 10 |
| 11093 | Eps-T Current | I16 | A | 10 |
| 11094 | Eps-R Power | I16 | W | 1 |
| 11095 | Eps-S Power | I16 | W | 1 |
| 11096 | Eps-T Power | I16 | W | 1 |
| 11097 | Eps Frequency | U16 | Hz | 100 |
| 11098 | Meter1-R Power | I16 | W | 1 |
| 11099 | Meter1-S Power | I16 | W | 1 |
| 11100 | Meter1-T Power | I16 | W | 1 |
| 11101 | Meter1 Power | I16 | W | 1 |
| 11102 | Meter2-R Power | I16 | W | 1 |
| 11103 | Meter2-S Power | I16 | W | 1 |
| 11104 | Meter2-T Power | I16 | W | 1 |
| 11105 | Meter2 Power | I16 | W | 1 |
| 11106 | Meter3-R Power | I16 | W | 1 |
| 11107 | Meter3-S Power | I16 | W | 1 |
| 11108 | Meter3-T Power | I16 | W | 1 |
| 11109 | Meter3 Power | I16 | W | 1 |
| 11110 | Load-R Power | I16 | W | 1 |
| 11111 | Load-S Power | I16 | W | 1 |
| 11112 | Load-T Power | I16 | W | 1 |
| 11113 | Load Power | I16 | W | 1 |

#### Versions again, parallel mode, meter current — 11114–11123 (V0.36)

| Address | Signal Name | Type | Unit | Gain | Scope |
|---|---|---|---|---|---|
| 11114 | Inverter Master Ver *(Chinese: master DSP)* | U16 | N/A | 1 | For example, value 100 represents version 1.00 |
| 11115 | Inverter Slave Ver *(Chinese: slave DSP)* | U16 | N/A | 1 | |
| 11116 | Inverter Hmi Ver *(Chinese: ARM)* | U16 | N/A | 1 | |
| 11117 | Bms Master Ver | U16 | N/A | 1 | |
| 11118 | Bms Slave Ver | U16 | N/A | 1 | |
| 11119 | Parallel Mode | U16 | N/A | 1 | Current machine parallel mode: 0-Single, 1-Master, 2-Slave |
| 11120 | SlaveID | U16 | N/A | 1 | Current slave ID: 0-8 corresponds to a maximum of nine slave machines; 0x55 indicates that it is not a slave |
| 11121 | Meter1-R Current | I16 | A | 100 | |
| 11122 | Meter1-S Current | I16 | A | 100 | |
| 11123 | Meter1-T Current | I16 | A | 100 | |

### A.4.5 32-bit powers — 11124–11157 (V0.36)

All `RO`, `I32`, unit `W`, gain `1`, quantity `2`. Scope of 11124: "N3 spec
(N3HV ver2.01)", in Chinese **"N3HV ver2.01 starts to support reading the
following data"**; of the other rows: "N3 spec".

| Address | Signal Name | Address | Signal Name |
|---|---|---|---|
| 11124 | Battery power | 11142 | Meter3-R Power |
| 11126 | Meter1-R Power | 11144 | Meter3-S Power |
| 11128 | Meter1-S Power | 11146 | Meter3-T Power |
| 11130 | Meter1-T Power | 11148 | Meter3 Power |
| 11132 | Meter1 Power | 11150 | Load-R Power |
| 11134 | Meter2-R Power | 11152 | Load-S Power |
| 11136 | Meter2-S Power | 11154 | Load-T Power |
| 11138 | Meter2-T Power | 11156 | Load Power |
| 11140 | Meter2 Power | | |

### A.4.6 System values — 12000–12008 (V0.36)

All `RO`, unit as given, gain `1`.

| Address | Signal Name | Type | Unit | Qty | Scope |
|---|---|---|---|---|---|
| 12000 | SysBatSOC | U16 | N/A | 1 | System battery SOC |
| 12001 | SysPvPower | I32 | W | 2 | Total input power of system PV |
| 12003 | SysInvActivePower / SysEPSPower | I32 | W | 2 | In grid connection mode: Invert power for the system. In off grid mode: System EPS power |
| 12005 | SysBatPower | I32 | W | 2 | Total system battery power |
| 12007 | SysLoadPower | I32 | W | 2 | System load power |

### A.4.7 Energy counters — 14000–14026

All `RO`, unit `KWh`, gain `10`. `U32` rows occupy 2 registers, `U16` rows 1.
**The Chinese names say which way the grid counters go**: feed-in is energy sent
to the grid, "Consumption" is energy taken from the grid.

| Address | Signal Name | Type | Qty | *(Chinese)* |
|---|---|---|---|---|
| 14000 | Total PV energy | U32 | 2 | total PV generation |
| 14002 | Today PV energy | U16 | 1 | PV generation today |
| 14003 | Total charge energy | U32 | 2 | total charged |
| 14005 | Today charge energy | U16 | 1 | charged today |
| 14006 | Total discharge energy | U32 | 2 | total discharged |
| 14008 | Today discharge energy | U16 | 1 | discharged today |
| 14009 | Total feed-in energy | U32 | 2 | **total energy fed to the grid** |
| 14011 | Today feed-in energy | U16 | 1 | energy fed to the grid today |
| 14012 | Total Consumption energy | U32 | 2 | **total energy taken from the grid** |
| 14014 | Today Consumption energy | U16 | 1 | energy taken from the grid today |
| 14015 | Total output energy | U32 | 2 | total output |
| 14017 | Today output energy | U16 | 1 | output today |
| 14018 | Total input energy | U32 | 2 | total input |
| 14020 | Today input energy | U16 | 1 | input today |
| 14021 | Total load energy | U32 | 2 | total load |
| 14023 | Today load energy | U16 | 1 | load today |
| 14024 | Total Eps energy | U32 | 2 | total EPS consumption |
| 14026 | Today Eps energy | U16 | 1 | EPS consumption today |

There is no register with the meters' own energy counters.

### A.4.8 System settings — 20000–20013

All `RW`, `U16`, unit `N/A`, gain `1`, quantity `1`.

| Address | Signal Name | Scope |
|---|---|---|
| 20000 | System on/off | 0: off, 1: on |
| 20001 | RTC-year | 0-99 |
| 20002 | RTC-month | 1-12 |
| 20003 | RTC-day | 1-31 |
| 20004 | RTC-hour | 0-23 |
| 20005 | RTC-minute | 0-59 |
| 20006 | RTC-second | 0-59 |
| 20007 | Language | 0 English, 1 Chinese, 2 Spanish, 3 French, 4 Italiano, 5 Deutsch, 6 Greek, 7 Polish |
| 20008 | Grid code | Refer to Table 2 (A.5.2) |
| 20009 | Meter1 Addr | 1-247 (1) |
| 20010 | Meter2 Addr | 1-247 (2) |
| 20011 | Meter3 Addr | 1-247 (3) |
| 20012 | Modbus Addr | 1-247 |
| 20013 | Password | 0-9999 |

### A.4.9 Feature settings — 20100–20124

`U16`, unit `N/A`, gain `1`, quantity `1` unless noted. Rows from 20110 on are
in V0.36 only.

| Address | Signal Name | R/W | Scope |
|---|---|---|---|
| 20100 | DRM0 state | RW | 0: disable, 1: enable |
| 20101 | Meter1 En/Dis | RW | 0: disable, 1: enable |
| 20102 | Remote power control Enable | RW | 0: disable, 1: enable |
| 20103 | ISO En/Dis | RW | 0: disable, 1: enable |
| 20104 | GFCI En/Dis | RW | 0: disable, 1: enable |
| 20105 | Anti-islanding En/Dis | RW | 0: disable, 1: enable |
| 20106 | Freq Protect Restrictive | RW | 0: disable, 1: enable |
| 20107 | Ground connect check En/Dis | RW | 0: disable, 1: enable |
| 20108 | Phase unbalance En/Dis | RW | 0: disable, 1: enable |
| 20109 | Bypass Relay En/Dis | RW | 0: disable, 1: enable |
| 20110 | Hot standby En/Dis | RW | 0: disable, 1: enable |
| 20111 | Meter2 En/Dis | RW | 0: disable, 1: enable |
| 20112 | Meter3 En/Dis | RW | 0: disable, 1: enable |
| 20113 | Battery Model(Set) | RW | 0: RENAC-TURBO, 1: DYNESS-TOWER-HV, 2: SANBESS-HV-V1, 3: NAHUI HV, 4: YOSHOPO HV, 5: CESC-HV-V1, 6: HAIER_HV, 7: DEMGC-HV, 8: JUST HV, 9: GS_HV_256 |
| 20114 | Battery Model(Disp) | **RO** | 0: NA, 1: TURBO_H1, 2: TURBO_H3, 3~20: Rsv, 21: DYNESS-TOWER-HV, 22: SANBESS_HV_V1, 23: NAHUI HV, 24: YOSHOPO HV, 25: CESC-HV-V1, 26: HAIER_HV, 27: DEMGC-HV, 28: JUST HV, 29: GS_HV_256 |
| 20115 | RCR En/Dis | RW | 0: disable, 1: enable |
| 20116 | Parallel Master Set | RW | 0: Single 1: Master 2: Slave (When setting, only 0 or 1 can be set, and 2 cannot be set. If there is already a Master in the system and other machine is set as Master, the system will encounter an error.) |
| 20117 | RSV | | *(Chinese: taken by the export limit)* |
| 20118 | RSV | | *(Chinese: taken by the export limit)* |
| 20119 | RSV | | *(Chinese: taken by the export limit)* |
| 20120 | RSV | | *(Chinese: taken by the export limit)* |
| 20121 | PeakShaving_RevSoc | RW | unit `%`; *(Chinese: SOC kept for PeakShaving mode)* |
| 20122 | EPS Mode | RW | 0: Disable, 1: Enable |
| 20123 | Main breaker current limit | RW | unit `A`; 10~250A |
| 20124 | Meter Model | RW | 0: SDM series *(Chinese adds the maker 东鸿)*, 1: R1-D140 *(Chinese adds "UK")*, 2: ADL200 *(Chinese adds the maker 安科瑞, Acrel)* |

20117–20120 have no R/W, type, unit or gain; their quantity is printed `N1`.
The change log says V0.31 added a "No Battery" option to 20113 and 20114; the
table does not show its value.

### A.4.10 Work mode and time-of-use — 21000–21022

All `RW`, quantity `1`.

| Address | Signal Name | Type | Unit | Gain | Scope |
|---|---|---|---|---|---|
| 21000 | Work mode | U16 | N/A | 1 | 0: Self use, 1: ForceTimeUse, 2: Back up, 3: Feed-in First, 5: Test |
| 21001 | P1GridCharge Flag | U16 | N/A | 1 | 0: disable, 1: enable |
| 21002 | ChargeStartTime1 Hour | U16 | N/A | 1 | 0-23 |
| 21003 | ChargeStartTime1 Minute | U16 | N/A | 1 | 0-59 |
| 21004 | ChargeEndTime1 Hour | U16 | N/A | 1 | 0-23 |
| 21005 | ChargeEndTime1 Minute | U16 | N/A | 1 | 0-59 |
| 21006 | P2GridCharge Flag | U16 | N/A | 1 | 0: disable, 1: enable |
| 21007 | ChargeStartTime2 Hour | U16 | N/A | 1 | 0-23 |
| 21008 | ChargeStartTime2 Minute | U16 | N/A | 1 | 0-59 |
| 21009 | ChargeEndTime2 Hour | U16 | N/A | 1 | 0-23 |
| 21010 | ChargeEndTime2 Minute | U16 | N/A | 1 | 0-59 |
| 21011 | BackUpGridCharge Flag | U16 | N/A | 1 | 0: disable, 1: enable |
| 21012 | BackupChargeStartTimeHour | U16 | N/A | 1 | 0-23 |
| 21013 | BackupChargeStartTimeMinute | U16 | N/A | 1 | 0-59 |
| 21014 | BackupChargeEndTimeHour | U16 | N/A | 1 | 0-23 |
| 21015 | BackupChargeEndTimeMinute | U16 | N/A | 1 | 0-59 |
| 21016 | Maximum set charge current | U16 | A | 10 | 0-30 |
| 21017 | Maximum set discharge current | U16 | A | 10 | 0-30 |
| 21018 | Minimum SoC | U16 | N/A | 1 | 5-100 % |
| 21019 | Minimum SoC-OnGrid | U16 | N/A | 1 | 5-100 % |
| 21020 | Export limit | U16 | W | 1 | 0-60000 |
| 21021 | Power limit percent | I16 | Pn/100 | 1 | [-100, 100] |
| 21022 | Test mode power command (V0.36) | I16 | W | 1 | Positive: discharge; Negative: Charging |

### A.4.11 Connect / reconnect — 22000–22008

| Address | Signal Name | R/W | Type | Unit | Gain | Scope |
|---|---|---|---|---|---|---|
| 22000 | Con/Recon Enable | RO | Bitfield16 | N/A | 1 | Bit0: soft start, Bit1: voltage para, Bit2: freq para |
| 22001 | Connect time | RW | U16 | s | 1 | 10-600 |
| 22002 | Connect power gradient | RW | U16 | %/min | 10 | 6-3000 |
| 22003 | Reconnect time | RW | U16 | s | 1 | 10-600 |
| 22004 | Reconnect power gradient | RW | U16 | %/min | 10 | 6-3000 |
| 22005 | Connect voltage high limit | RW | U16 | V | 10 | 230-300 |
| 22006 | Connect voltage low limit | RW | U16 | V | 10 | 150-230 |
| 22007 | Connect frequency high limit | RW | U16 | Hz | 100 | 50-65 |
| 22008 | Connect frequency low limit | RW | U16 | Hz | 100 | 45-60 |

### A.4.12 Voltage protection — 22100–22110

| Address | Signal Name | R/W | Type | Unit | Gain | Scope |
|---|---|---|---|---|---|---|
| 22100 | Voltage Protect Enable | RO | Bitfield16 | N/A | 1 | Bit0: level1 protect, Bit1: level2 protect, Bit2: 10min volt protect |
| 22101 | Voltage high limit1 | RW | U16 | V | 10 | 230-300 |
| 22102 | Voltage high limit1 protect time | RW | U16 | ms | 0.1 | 20-100000 ms |
| 22103 | Voltage high limit2 | RW | U16 | V | 10 | 230-300 |
| 22104 | Voltage high limit2 protect time | RW | U16 | ms | 0.1 | 20-100000 ms |
| 22105 | Voltage low limit1 | RW | U16 | V | 10 | 50-230 |
| 22106 | Voltage low limit1 protect time | RW | U16 | ms | 0.1 | 20-100000 ms |
| 22107 | Voltage low limit2 | RW | U16 | V | 10 | 50-230 |
| 22108 | Voltage low limit2 protect time | RW | U16 | ms | 0.1 | 20-100000 ms |
| 22109 | 10min voltage high limit | RW | U16 | V | 10 | 230-300 |
| 22110 | Voltage Protect Activate | RW | Bitfield16 | N/A | 1 | Bit0: level1 high, Bit1: level2 high, Bit2: level1 low, Bit3: level2 low, Bit4: 10min volt protect |

### A.4.13 Frequency protection — 22200–22209

| Address | Signal Name | R/W | Type | Unit | Gain | Scope |
|---|---|---|---|---|---|---|
| 22200 | Frequency Protect Enable | RO | Bitfield16 | N/A | 1 | Bit0: level1 protect, Bit1: level2 protect |
| 22201 | Frequency high limit1 | RW | U16 | Hz | 100 | 50-65 |
| 22202 | Frequency high limit1 protect time | RW | U16 | ms | 0.1 | 20-100000 ms |
| 22203 | Frequency high limit2 | RW | U16 | Hz | 100 | 50-65 |
| 22204 | Frequency high limit2 protect time | RW | U16 | ms | 0.1 | 20-100000 ms |
| 22205 | Frequency low limit1 | RW | U16 | Hz | 100 | 45-60 |
| 22206 | Frequency low limit1 protect time | RW | U16 | ms | 0.1 | 20-100000 ms |
| 22207 | Frequency low limit2 | RW | U16 | Hz | 100 | 45-60 |
| 22208 | Frequency low limit2 protect time | RW | U16 | ms | 0.1 | 20-100000 ms |
| 22209 | Frequency Protect Activate | RW | Bitfield16 | N/A | 1 | Bit0: level1 high, Bit1: level2 high, Bit2: level1 low, Bit3: level2 low |

### A.4.14 P(f) — active power vs frequency — 23000–23010

All `RW`, quantity `1`.

| Address | Signal Name | Type | Unit | Gain | Scope |
|---|---|---|---|---|---|
| 23000 | P(f) Enable | U16 | N/A | 1 | 0: disable, 1: enable |
| 23001 | Mode | U16 | N/A | 1 | 0: fstop deactivated, 1: fstop activated |
| 23002 | P(f) enter delay | U16 | ms | 1 | 0-5000 |
| 23003 | Overfrequency start frequency | U16 | Hz | 100 | 50-55 |
| 23004 | Overfrequency droop | U16 | N/A | 100 | 2 %-12 % |
| 23005 | Overfrequency recover frequency | U16 | Hz | 100 | 50-55 |
| 23006 | Underfrequency start frequency | U16 | Hz | 100 | 45-50 |
| 23007 | Underfrequency droop | U16 | N/A | 100 | 2 %-12 % |
| 23008 | Underfrequency recover frequency | U16 | Hz | 100 | 45-50 |
| 23009 | Power recover gradient | U16 | %/min | 10 | 6-3000 |
| 23010 | Power recover delay | U16 | s | 1 | 0-600 |

### A.4.15 P(u) — active power vs voltage — 23100–23109

All `RW`, quantity `1`.

| Address | Signal Name | Type | Unit | Gain | Scope |
|---|---|---|---|---|---|
| 23100 | P(u) enable | U16 | N/A | 1 | 0: disable, 1: enable |
| 23101 | V1 | U16 | V | 10 | 150-300 |
| 23102 | V2 | U16 | V | 10 | 150-300 |
| 23103 | V3 | U16 | V | 10 | 150-300 |
| 23104 | V4 | U16 | V | 10 | 150-300 |
| 23105 | P1 | U16 | Pn/100 | 1 | 0-100 |
| 23106 | P4 | U16 | Pn/100 | 1 | 0-100 |
| 23107 | P(u) delay | U16 | s | 1 | 0-10 |
| 23108 | power decline gradient | U16 | (Pn/100)/s | 1 | 1-100 |
| 23109 | P(u) Tau (V0.36) | U16 | s | 1 | 3-60 |

### A.4.16 Reactive power — 23200–23225

All `RW`, quantity `1` unless noted.

The power-factor rows (23201, 23205, 23207, 23209, 23211) share one scope:
**> 0: over-Excited [0.8, 1]; < 0: under-Excited, [-1, -0.8]**.

| Address | Signal Name | Type | Unit | Gain | Scope |
|---|---|---|---|---|---|
| 23200 | Reactive power control mode | U16 | N/A | 1 | 0: None, 1: Fixed PF, 2: Fixed Q, 3: CosphiP, 4: Q(U) |
| 23201 | Fixed PF | I16 | N/A | 100 | PF scope (above) |
| 23202 | Fixed Q | I16 | Var | 0.1 | [-Pn, Pn] |
| 23203 | CosphiP_LockinV | U16 | V | 10 | 200-300 |
| 23204 | CosphiP_LockoutV | U16 | V | 10 | 200-300 |
| 23205 | CosphiP_PF1 | I16 | N/A | 100 | PF scope |
| 23206 | CosphiP_P1 | U16 | Pn/100 | 1 | 0-100 |
| 23207 | CosphiP_PF2 | I16 | N/A | 100 | PF scope |
| 23208 | CosphiP_P2 | U16 | Pn/100 | 1 | 0-100 |
| 23209 | CosphiP_PF3 | I16 | N/A | 100 | PF scope |
| 23210 | CosphiP_P3 | U16 | Pn/100 | 1 | 0-100 |
| 23211 | CosphiP_PF4 | I16 | N/A | 100 | PF scope |
| 23212 | CosphiP_P4 | U16 | Pn/100 | 1 | 0-100 |
| 23213 | Q(U) enter delay | U16 | s | 1 | 0-60 |
| 23214 | Q(U) LockinP | U16 | Pn/100 | 1 | 0-100 |
| 23215 | Q(U) LockoutP | U16 | Pn/100 | 1 | 0-100 |
| 23216 | Qu_V1 | U16 | Un/100 | 1 | 0-130 |
| 23217 | Qu_Q1 | I16 | Pn/100 | 100 | [-100, 100]; quantity printed `10` |
| 23218 | Qu_V2 | U16 | Un/100 | 1 | 0-130 |
| 23219 | Qu_Q2 | I16 | Pn/100 | 100 | [-100, 100]; quantity printed `10` |
| 23220 | Qu_V3 | U16 | Un/100 | 1 | 0-130 |
| 23221 | Qu_Q3 | I16 | Pn/100 | 100 | [-100, 100]; quantity printed `10` |
| 23222 | Qu_V4 | U16 | Un/100 | 1 | 0-130 |
| 23223 | Qu_Q4 | I16 | Pn/100 | 100 | [-100, 100]; quantity printed `10` |
| 23224 | Qu_Tau (V0.36) | U16 | s | 1 | 3-60 |
| 23225 | MinCosphi (V0.36) | U16 | `100` | 1 | [0.4, 1] |

### A.4.17 Ride-through — 23300–23316

All `RW`, `U16`, quantity `1`.

| Address | Signal Name | Unit | Gain | Scope |
|---|---|---|---|---|
| 23300 | UVRT enable | N/A | 1 | 0: disable, 1: enable |
| 23301 | OVRT enable | N/A | 1 | 0: disable, 1: enable |
| 23302 | UVRT V1 | Un/100 | 1 | 0-100 |
| 23303 | UVRT T1 | ms | 0.1 | 10-60000 ms |
| 23304 | UVRT V2 | Un/100 | 1 | 0-100 |
| 23305 | UVRT T2 | ms | 0.1 | 10-60000 ms |
| 23306 | UVRT V3 | Un/100 | 1 | 0-100 |
| 23307 | UVRT T3 | ms | 0.1 | 10-60000 ms |
| 23308 | OVRT V1 | Un/100 | 1 | 100-130 |
| 23309 | OVRT T1 | ms | 0.1 | 10-60000 ms |
| 23310 | OVRT V2 | Un/100 | 1 | 100-130 |
| 23311 | OVRT T2 | ms | 0.1 | 10-60000 ms |
| 23312 | OVRT V3 | Un/100 | 1 | 100-130 |
| 23313 | OVRT T3 | ms | 0.1 | 10-60000 ms |
| 23314 | Zero current under voltage threshold | Un/100 | 1 | 20-100 |
| 23315 | Zero current over voltage threshold | Un/100 | 1 | 100-130 |
| 23316 | Zero current mode En/Dis (V0.36) | N/A | 1 | 0: disable, 1: enable |

### A.4.18 ROCOF — 23400–23401

| Address | Signal Name | R/W | Type | Unit | Gain | Scope |
|---|---|---|---|---|---|---|
| 23400 | ROCOF enable | RW | U16 | N/A | 1 | 0: disable, 1: enable |
| 23401 | ROCOF threshold | RW | U16 | Hz/s | 10 | 0.1-5 |

### A.4.19 Commands — 24000–24004

Write-only. `24000`–`24003` have no type, unit or gain.

| Address | Signal Name | R/W | Type | Unit | Gain | Qty | Scope |
|---|---|---|---|---|---|---|---|
| 24000 | Clear events *(Chinese: clear the event list)* | WO | | | | 1 | |
| 24001 | Clear energy *(Chinese: clear the generated energy)* | WO | | | | 1 | |
| 24002 | Factory reset | WO | | | | 1 | |
| 24003 | Battery awake | WO | | | | 1 | |
| 24004 | Start Self-Test | WO | U16 | N/A | 1 | 1 | 0: Start |

### A.4.20 Customer platform proprietary data area — 40000–41135 (V0.36)

All `U16`, unit `N/A`, gain `1`. A row "Rev" stands between 40001 and 41000.

| Address | Signal Name | R/W | Qty | Scope |
|---|---|---|---|---|
| 40000 | Clear hardware faults | WO | 1 | 0xAA: Clear hardware faults |
| 40001 | Downlink BMS transparent data transmission | WO | 8 | 0xB30000 + SA*256 + Addr (SA: 1-2, reserved two frames with a total of 16 bytes, device address Addr=1~F, up to 15 devices can communicate in parallel) |
| 41000 | Fault extension C | RO | 4 | CAN ID: 0xC30000+Addr. See Appendix C for details (Table C_1, A.5.3) |
| 41004 | Alarm extension E | RO | 4 | CAN ID: 0xE40000+Addr. See Appendix E for details (Table E_1, A.5.3) |
| 41008 | Uplink BMS transparent data transmission | RO | 128 | 0xA30000 + SA*256 + Addr (SA: 1-32, reserved 32 frames totaling 256 bytes, device address Addr=1~F, up to 15 devices can communicate in parallel) |

The CAN IDs are those of the battery's CAN bus: these registers pass BMS frames
through the inverter.

## A.5 Tables

### A.5.1 Table 1, fault bits

The table numbers the bits 1 to 176 through the sixteen words: **bit id n is
bit (n − 1) mod 16 of Fault (n − 1) div 16 + 1**, so bit id 1 is bit 0 of
Fault 1 (11060). The meaning column translates the Chinese one. "REV" is
reserved.

**Fault 1 — 11060**

| Bit | Id | Description | Meaning |
|---|---|---|---|
| 0 | 1 | HardwareTrip | hardware protection (overcurrent, overvoltage, etc.) |
| 1 | 2 | MainsLost | grid lost |
| 2 | 3 | GridVoltFault | grid voltage fault |
| 3 | 4 | GridFreqFault | grid frequency fault |
| 4 | 5 | PvVoltFault | PV overvoltage |
| 5 | 6 | BusVoltFault | bus overvoltage |
| 6 | 7 | BatteryVoltFault | battery overvoltage |
| 7 | 8 | Ac10MinsVoltFault | grid 10 min overvoltage |
| 8 | 9 | Dci_OCP | DC part of the output current too high |
| 9 | 10 | Dcv_OVP | DC part of the off-grid voltage too high |
| 10 | 11 | SW_OCP | software overcurrent |
| 11 | 12 | RC_OCP | leakage current too high |
| 12 | 13 | IsolationFault | insulation resistance too low |
| 13 | 14 | TemperatureOverFault | over temperature |
| 14 | 15 | BatteryConnDirFault | battery connected the wrong way round |
| 15 | 16 | SampleConsistenceFault | sampling consistency fault |

**Fault 2 — 11061**

| Bit | Id | Description | Meaning |
|---|---|---|---|
| 0 | 17 | EpsOverLoad | off-grid overload |
| 1 | 18 | POverLoad | on-grid overload |
| 2 | 19 | InputConfigFault | PV input configuration fault |
| 3 | 20 | BatLowFault | battery low while off grid |
| 4 | 21 | AuxVolt Error | auxiliary power supply fault |
| 5 | 22 | Grid Flashover | grid flash |
| 6 | 23 | Ground fault | earth fault |
| 7 | 24 | BMS_Lost | BMS communication fault |
| 8 | 25 | InternalCommsFault | communication fault between the master and slave control chips |
| 9 | 26 | Out_Fan_DeviceFault | outer fan fault |
| 10 | 27 | HCT_DeviceFault | AD sampling fault |
| 11 | 28 | EepromFault | DSP EEPROM fault |
| 12 | 29 | RCD_Dev_Fault | leakage current detection circuit fault |
| 13 | 30 | EpsRelayFault | off-grid relay fault |
| 14 | 31 | GridRelayFault | on-grid relay fault |
| 15 | 32 | Other_DeviceFault | other device fault |

**Fault 3 — 11062**

| Bit | Id | Description | Meaning |
|---|---|---|---|
| 0 | 33 | Eps_OCP | off-grid overcurrent |
| 1 | 34 | BypassRelayFault | bypass relay fault |
| 2–15 | 35–48 | REV | |

**Fault 4 — 11063**

| Bit | Id | Description | Meaning |
|---|---|---|---|
| 0 | 49 | cFault_InvOcp | software overcurrent |
| 1 | 50 | cFault_HwInvOcp | hardware overcurrent |
| 2 | 51 | cFault_PvCurt | input current fault |
| 3 | 52 | cFault_HwBusOvp | hardware bus overvoltage |
| 4 | 53 | cFault_HwPvOcp | hardware input overcurrent |
| 5 | 54 | cFaultItalySelftest | autotest fault |
| 6 | 55 | cFault_PvNegCurt | PV current fault |
| 7 | 56 | Island error | islanding fault |
| 8 | 57 | PLL Error | phase lock failed |
| 9 | 58 | Arc Device Fault | AFCI self-test fault |
| 10 | 59 | Inner Fan_DeviceFault | inner fan fault |
| 11 | 60 | CT Lost | CT lost |
| 12 | 61 | parallel fault | parallel operation fault |
| 13–15 | 62–64 | REV | |

**Fault 5 — 11064 and Fault 6 — 11065:** ids 65–96, all REV.

**Fault 7 — 11066**

| Bit | Id | Description | Meaning |
|---|---|---|---|
| 0 | 97 | HmiEepromFault | HMI EEPROM fault |
| 1 | 98 | Meter1_Lost | meter 1 communication fault |
| 2 | 99 | SciCommsFault | ARM to master DSP communication failed; shown as "DSP Lost Fault" on the high-voltage storage inverter's screen, as "Anti-PID" on the grid inverter's |
| 3 | 100 | Meter2_Lost | meter 2 communication fault |
| 4 | 101 | Meter3_Lost | meter 3 communication fault |
| 5–15 | 102–112 | REV | |

**Fault 8 — 11067**

| Bit | Id | Description | Meaning |
|---|---|---|---|
| 0 | 113 | BMS AD_AFE Fault | difference between the battery's AD total voltage and AFE total voltage too large |
| 1 | 114 | BMS Tepr Fault | battery temperature sensor fault |
| 2 | 115 | BMS InCom Fault | battery internal communication fault |
| 3 | 116 | BMS_Other_Fault | other battery fault |
| 4 | 117 | BMS PreChg Fault | battery precharge fault |
| 5 | 118 | BMS Relay Fault | battery relay fault |
| 6 | 119 | BMS Cell Fault | battery cell damaged |
| 7 | 120 | `44` | `44` |
| 8 | 121 | BMS Volt Fault | battery voltage sensor fault |
| 9 | 122 | BMS OutCom Fault | battery external communication fault |
| 10 | 123 | BMS ISO Fault | battery insulation check failed |
| 11 | 124 | BMS Check Fault | battery self-check failed |
| 12–15 | 125–128 | REV | |

**Fault 9 — 11068**

| Bit | Id | Description | Meaning |
|---|---|---|---|
| 0 | 129 | BMS Protect LV | battery discharge low-voltage protection |
| 1 | 130 | BMS Protect OV | battery charge overvoltage protection |
| 2 | 131 | REV | |
| 3 | 132 | REV | |
| 4 | 133 | BMS Prot TemLow | battery low-temperature protection |
| 5 | 134 | BMS Prot TemHigh | battery high-temperature protection |
| 6 | 135 | BMS Prot TemLow | battery low-temperature protection |
| 7 | 136 | BMS Prot TemHigh | battery high-temperature protection |
| 8 | 137 | BMS Prot ChgOC | battery charge overcurrent protection |
| 9 | 138 | BMS Prot DsgOC | battery discharge overcurrent protection |
| 10 | 139 | BMS_Prot_TemDiff | battery temperature difference too large, protection |
| 11 | 140 | BMS_Protect_AD_AFE | difference between the battery's AD total voltage and AFE total voltage too large, protection |
| 12 | 141 | BMS_Protect_Hard_OC | battery hardware overcurrent protection |
| 13–15 | 142–144 | REV | |

**Fault 10 — 11069**

| Bit | Id | Description | Meaning |
|---|---|---|---|
| 0 | 145 | BMS_Alarm_DSG_UV | battery discharge low-voltage alarm |
| 1 | 146 | BMS_Alarm_CHG_OV | battery charge high-voltage alarm |
| 2 | 147 | REV | |
| 3 | 148 | REV | |
| 4 | 149 | BMS_Alarm_CHG_UT | battery charge low-temperature alarm |
| 5 | 150 | BMS_Alarm_CHG_OT | battery charge high-temperature alarm |
| 6 | 151 | BMS_Alarm_DSG_UT | battery discharge low-temperature alarm |
| 7 | 152 | BMS_Alarm_DSG_OT | battery discharge high-temperature alarm |
| 8 | 153 | BMS_Alarm_CHG_OC | battery charge overcurrent alarm |
| 9 | 154 | BMS_Alarm_DSG_OC | battery discharge overcurrent alarm |
| 10 | 155 | BMS_Alarm_TemDiff | battery temperature difference too large, alarm |
| 11–15 | 156–160 | REV | |

**Fault 11 — 11070 to Fault 16 — 11075:** ids 161–176 and the rest, all REV.

### A.5.2 Table 2, grid codes (20008)

| No. | Grid code | No. | Grid code | No. | Grid code | No. | Grid code |
|---|---|---|---|---|---|---|---|
| 0 | VDE4105-DE | 14 | VDE0126-DE | 28 | NZ4777 | 42 | Brazil-W |
| 1 | CEI0-21 | 15 | CEI0-16 | 29 | Philippines | 43 | EN50549-PL-W |
| 2 | AS4777_A | 16 | G98 | 30 | IEC61727-SL-W | 44 | Brazil-180s-W |
| 3 | RD1699 | 17 | Greece Island | 31 | PEA | 45 | UNE217002-ES |
| 4 | EN50549 | 18 | EN50549-CZ | 32 | PEA-W | 46 | G98-NI |
| 5 | EN50549-DK-W | 19 | IEC61727-IN | 33 | IEC61627-VN | 47 | G99-NI |
| 6 | Greece | 20 | Korea | 34 | IEC61627-VN-W | 48 | EN50549-NW |
| 7 | EN50549-NL | 21 | EN50549-SW | 35 | Tunisia | 49 | EN50549-NW-LV |
| 8 | C10/11 | 22 | China-W | 36 | MEA | 50 | IEC61727-LV |
| 9 | G99 | 23 | China-H | 37 | MEA-W | 51 | EN50549-IR\*/ |
| 10 | China | 24 | IEC61727-IN-W | 38 | Brazil-LV | 52 | Austria |
| 11 | VDE0126-FR | 25 | Brazil | 39 | EN50549-DK-E | 53 | AS4777_B |
| 12 | EN50549-PL | 26 | IEC61727-SL | 40 | Tunisia-W | 54 | AS4777_C |
| 13 | Brazil-180s | 27 | Mexico | 41 | Chile | 55 | EN50549-SIST |

### A.5.3 Tables C_1 and E_1, BMS fault and alarm extensions (41000, 41004)

**Table C_1, System error list Extension C_1**

| Bit | Fault |
|---|---|
| Bit0 | CAN communication fault |
| Bit1 | Insulation fault |
| Bit2 | Precharge fault |
| Bit3 | Hardware overvoltage |
| Bit4 | Hardware overtemperature |
| Bit5 | Hardware charging overcurrent |
| Bit6 | Hardware discharge overcurrent |
| Bit7–Bit15 | Reserve |

**Table E_1, System Alarm list Extension E_1**

| Bit | Fault |
|---|---|
| Bit0 | The version of the slave control software is inconsistent |
| Bit1 | Battery imbalance alarm |
| Bit2–Bit15 | Reserve |

### A.5.4 Data classification and explanation

How each block is read and written, as printed.

| Data address | Data content |
|---|---|
| 20000 | System on/off / Single read, single write |
| 20001-20006 | RTC time / Block reading and writing |
| 20007-20013 | Basic param / Block reading and single write |
| 20100-20114 | Feature param / Block reading and single write |
| 21000 | Work mode / Single read, single write |
| 21001-21010 | Force time use / Block reading and writing. In Force time use mode, this parameter is valid, but in other modes, it is not displayed. |
| 21011-21015 | Back up / Block reading and writing. In Back up mode, this parameter is valid, but in other modes, it is not displayed. |
| 21022 | Test / Single read, single write. In Test mode, this parameter is valid, but in other modes, it is not displayed. |
| 21016-21021 | Function param / Block reading and single write |
| 22000-22008 | Safety-Connect para / Block reading and writing. Remark: 22000 register bit0 is 1, indicating that the 22001-22004 registers are valid under the current safety regulations; 22000 register bit1 is 1, indicating that the 22005-22006 registers are valid under the current safety regulations; The 22000 register bit2 is 1, indicating that the 22007-22008 registers are valid under the current safety regulations. |
| 22100-22110 | Safety - Voltage para / Block reading and writing. Remark: 22100 register bit0 is 1, indicating that the first level voltage protection is effective under current safety regulations; 22100 register bit1 is 1, indicating that the second level voltage protection is effective under current safety regulations; 22100 register bit2 is 1, indicating that the ten minute overvoltage protection is effective under current safety regulations. |
| 22200-22209 | Safety - Frequency para / Block reading and writing. Remark: 22200 register bit0 is 1, indicating that the first level frequency protection is effective under the current safety regulations; 22200 register bit1 is 1, indicating that the second level frequency protection is effective under the current safety regulations. |
| 23000-23010 | P(f) / Block reading and writing |
| 23100-23109 | P(u) / Block reading and writing |
| 23200-23225 | Reavtive power / Block reading and writing |
| 23300-23316 | UVRT/OVRT / Block reading and writing |
| 23400-23401 | ROCOF / Block reading and writing |
| 24000-24004 | Command / single write |
| 40000 | Command / single write |
| 40001-40008 | Block writing |
| 41000-41135 | Block reading |

### A.5.5 Change log of V0.36

| Item | Version | Description | Date |
|---|---|---|---|
| 1 | V0.19 | 1: Add CESC-HV-V1/HAIER_HV for 20113 and 20114. 2: Add Polish for 20007. 3: Add CT direction setting for 50028 meter 1. 4: Modify battery type for 20113 and 20114. | 20230913 |
| 2 | V0.20 | 1: Add battery type for 20113 and 20114. | 20231030 |
| 3 | V0.21 | 1: Add battery model GS_HV_2.56 in 20113/20114. | 20231103 |
| 4 | V0.22 | 1: *(Chinese: add register 20116 to set the parallel mode)* 2: *(Chinese: add three registers 11121, 11122, 11123 to read the phase currents)* | 20231206, 20231219 |
| 5 | V0.28 | *(Chinese: add 10183~10199)* | 20240514 |
| 6 | V0.30 | *(Chinese: add 20117~20129)* | 20240904 |
| 7 | V0.31 | 1: *(Chinese: add a new No Battery option to 20113 and 20114)* | 20241015 |
| 9 | V0.36 | 1: *(Chinese: add registers 11124~11156)* | 20250702 |

There is no item 8. **50028 appears only here**: the register table has no row
for it.

## A.6 Where V1.00 differs

Every name, type, unit, gain, address and quantity of V1.00 is in V0.36 as
well, the same, except:

| Register | V1.00 | V0.36 |
|---|---|---|
| 23201, 23205, 23207, 23209, 23211 (PF) scope | > 0: over-Excited [80,100]; < 0: under-Excited [-100,-80] | > 0: over-Excited [0.8, 1]; < 0: under-Excited, [-1, -0.8] |
| 23202 Fixed Q | gain 1; > 0: over-Excited [0,3600]; < 0: under-Excited [-3600,0] | gain 0.1; [-Pn, Pn] |
| 23217, 23219, 23221, 23223 Qu_Q | quantity 1; > 0: over-Excited [60,100]; < 0: under-Excited [-100,-60] | quantity printed `10`; [-100, 100] |
| 20007 Language | 0 English only | 0–7 (A.4.8) |
| 20008 Grid code | no scope | Table 2 |
| 21000 Work mode | 0–3 | 0–3 and 5: Test |
| 11060 Fault 1 | no scope; no fault table | Refer to Table 1 |

V1.00 lacks: function `0x41`; 10183–10199; 11114–11157; 12000–12008;
20110–20124; 21022; 23109; 23224–23225; 23316; 40000–41135; Tables 1, 2, C_1
and E_1; the data classification; the change log. V1.00 ends at 24004.

---

## Transcription notes

V0.36 was extracted with `pdftotext -table -enc UTF-8` (Xpdf 4.00) and read row
by row. **Without `-enc UTF-8` the Chinese column and the `℃` unit drop out**:
the temperature units then look blank, as V1.00's did in its transcription,
which did not use it. Points where the source is unclear, recorded rather than
guessed:

* **`Bitfield16` wraps as `Bitfie` / `ld16`**, and long names wrap the same way
  (`BMS-ChargeCutoffVoltag` / `e`); joined here.
* **Gain 1000 of 11032–11033 wraps as `100` / `0`.**
* **Fault names** carry runs of spaces in the extraction (`BMS  Tepr   Fault`,
  `Island    error`); collapsed to one space here. Underscores are as printed.
* **Fault bit id 120** (Fault 8 bit 7) reads `44` in both the English and the
  Chinese column.
* **Fault bit ids 133–136**: 133 and 135 have the same name and the same
  Chinese text, and so do 134 and 136. Probably charge and discharge, but the
  table does not say.
* **Grid code 51** is printed `EN50549-IR*/`, like the end of a C comment.
* **22200** reads `Frequency20113 Protect Enable` in the extraction: a stray
  `20113` in the name cell.
* **23225 MinCosphi** has unit `100` and gain `1`; its scope [0.4, 1] fits a
  gain of 100. Most likely the two cells are swapped.
* **Qu_Q quantity `10`** on 23217, 23219, 23221, 23223, where every register is
  one word: see guess G9.
* **20117–20120** have quantity `N1`.
* **The change log** names the battery model `GS_HV_2.56`; the table
  `GS_HV_256`. It skips item 8. It says V0.30 added 20117~20129; the table ends
  at 20124.
* **The meter makers** in 20124 are in Chinese only: 东鸿 for SDM, 安科瑞 (Acrel)
  for ADL200.
* For V1.00, a plain `pdftotext -layout` pass mis-assigns addresses around
  11058–11062 through column collision, shifting the Fault block by two. Use
  `-table` for both documents.

---

# Part B — this unit, the web page, findings and guesses

## 4. Labels, sources, the unit

Every statement below carries one of three labels:

- **Measured** — read from the inverter; the bytes are in the sources below.
- **Confirmed** — two independent sources agree: the inverter's value and
  Renac's web page, or the inverter and the app, or the inverter and a vendor
  document, or two register sets.
- **Guess** — not proven. The evidence is given, and how it could be settled.
  Section 8 lists every guess in one place.

The unit: model `N3-HV-5.0`, its serial not published, firmware master
1.21, slave 1.00, HMI 2.03, protocol version 0.39, grid code Greece, **no
battery** (as of 2026-10-14). Module HF-LPT270, firmware
`LFWIFI202406060000`.

| Source | What | When |
|---|---|---|
| captures 1 and 2, `conversation.yml`, `conversation2.raw` | the cloud's sessions, captured | 2026-09-18, night, idle |
| capture 3, `conversation3.raw` | the same, inverter generating | 2026-09-19 10:53 |
| "the relay run" | `tools/cloud_relay.py --live` between the module and the cloud, its log: one connection, 12 polls 5 min apart | 2026-10-13 23:29 → 2026-10-14 00:28, night, idle |
| `conversation4.raw` | the relay run's first poll plus the keepalive, each reply as the cloud got it | from that run's log |
| Renac web portal, device page, tab "Para setting", after pressing every Read | labels, ranges, values | 2026-10-14 00:49 |
| [PROTOCOL.md](PROTOCOL.md) §5, §7, §8 | the app's decode and the first capture analysis | 2026-09 |
| V0.36 (Part A) | the vendor's newer register table | read 2026-12-14 |

The captures and the log are not in this repo: they hold the unit's serials
and network addresses.

**Measured: between captures 2 and 3 and the relay run, 24 days apart, only the
live values (11000 block, 11124 block), the energy counters (14000 block) and
the clock (20001–20006) changed.** Every other reply, settings, protection,
identity and every register no document lists included, is byte-identical in
all three.

## 5. The documents' registers, checked

### 5.1 Against the web page

The "Para setting" tab of Renac's portal, after Read, against the registers in
the relay run. The page's Read does not send a Modbus request at once: the
cloud answers it from its own copy and polls the inverter on its own schedule
(tried several times on 2026-10-14).

| Page section and label | Register | Raw value | Page shows | Result |
|---|---|---|---|---|
| Basic, System switch | 20000 | 1 | ON | confirmed |
| Basic, Date&Time | 20001–20006 | the clock | local date and time | confirmed (the cloud writes it, 5.3) |
| Basic, Language | 20007 | 0 | English | confirmed |
| Basic, Country regulation | 20008 | 6 | Greece | **confirmed: grid code 6 = Greece**, as in V0.36's Table 2 |
| Basic, Meter1/2/3 address[1,247] | 20009–20011 | 1, 1, 1 | 1, 1, 1 | confirmed |
| Basic, Modbus address[1,247] | 20012 | 1 | 1 | confirmed |
| Basic, Password[0,9999] | 20013 | 0 | 1 | the page most likely hides the real value |
| Basic, DRM0 state | 20100 | 0 | Disabled | confirmed |
| Basic, Meter1 En/Dis | 20101 | 1 | Enable | confirmed |
| Basic, Phase unbalance En/Dis | 20108 | 0 | Disabled | confirmed |
| Basic, Bypass relay En/Dis | 20109 | 0 | Disabled | confirmed |
| Basic, Meter2 En/Dis | 20111 | 0 | Disabled | confirmed (V0.36) |
| Basic, Meter3 En/Dis | 20112 | 0 | Disabled | confirmed (V0.36) |
| Basic, Battery model | 20113 / 20114 | 254 / 254 | No Battery | **confirmed: 254 = No Battery**, the option V0.31 added without printing its value; every capture is of this unit without a battery |
| Basic, RCR En/Dis | 20115 | 0 | Disabled | confirmed (V0.36) |
| Basic, Parallel master | 20116 | 0 | Single | confirmed (V0.36) |
| Basic, EPS mode | 20122 | 1 | Enable | confirmed (V0.36) |
| Working mode | 21000 | 0 | Self use | confirmed |
| Function, Max charge / discharge current[0,50](A) | 21016, 21017 | 300, 300 | 30, 30 | gain 10 confirmed; **the page's range is 0–50 A, the documents' 0–30** |
| Function, Min SOC / Min SOC-OnGrid | 21018, 21019 | 5, 5 | 5, 5 | confirmed |
| Function, Export limit | 21020 | 0 | 0 | confirmed |
| Function, Power limit percent | 21021 | 100 | 100 | confirmed |
| Safety connect, Connect / Reconnect time | 22001, 22003 | 10, 10 | 10, 10 s | confirmed |
| Safety connect, Connect / Reconnect power gradient | 22002, 22004 | 6000, 6000 | 600, 600 %/min | gain 10 confirmed |
| Safety connect, Voltage high / low limit | 22005, 22006 | 2530, 2070 | 253, 207 V | confirmed |
| Safety connect, Frequency high / low limit | 22007, 22008 | 5010, 4990 | 50.1, 49.9 Hz | confirmed |
| Safety voltage, Voltage high limit1 / limit2 | 22101, 22103 | 2645, 2645 | 264.5 V | confirmed |
| Safety voltage, Voltage low limit1 / limit2 | 22105, 22107 | 1840, 1840 | 184 V | confirmed |
| Safety voltage and frequency, the eight protect times | 22102…22108, 22202…22208 | 50 each | 500 ms | gain 0.1 confirmed: ms = raw / 0.1 |
| Safety voltage, Voltage high 10 min | 22109 | 2530 | 253 V | confirmed |
| Safety voltage, Voltage protect activate | 22110 | 31 | all five ticked | confirmed bit for bit |
| Safety frequency, Frequency high limit1 / limit2 | 22201, 22203 | 5050, 5050 | 50.5 Hz | confirmed |
| Safety frequency, Frequency low limit1 / limit2 | 22205, 22207 | 4950, 4950 | 49.5 Hz | confirmed |
| Safety frequency, Frequency protect activate | 22209 | 15 | all four ticked | confirmed |
| Con/Recon enable, Voltage protect enable, Frequency protect enable | 22000, 22100, 22200 (RO) | 7, 5, 1 | every box empty | the page does not show these read-only bitfields |
| Command, Clear events … Start self-Test | 24000–24004 | — | buttons | names match; not tried |

Documented registers the page does not show: 20102–20107 (remote power
control, ISO, GFCI, anti-islanding, restrictive frequency protection, ground
check), 20110 (hot standby), 21001–21015 (charge windows; probably the
"Intelligent Mode" tab, not looked at) and 23000–23401 (P(f), P(u), reactive
power, ride-through, ROCOF). The page settings that have no documented register
are in section 7.

### 5.2 Against the app

From [PROTOCOL.md](PROTOCOL.md) §8, where the documents are right and the app is
wrong:

- 11094–11096 Eps power are I16, signed; the app reads them unsigned.
- 11088–11090 Eps voltage are U16; the app reads them signed (no visible effect
  below 3276.7 V).
- 11040 bit 3 is the forced charge request and bit 4 the balance charge
  request; the app looks at bits 2–0 only.

**The fault bit names.** The app (`PubCal.stofault*`, PROTOCOL.md §5) names
Fault 1, 2, 7, 8, 9 and 10; V0.36's Table 1 names Fault 1, 2, 3, 4, 7, 8, 9
and 10. Fault 1 is the same in both, bit for bit, which confirms that bit id 1
is bit 0. The others:

| Word | App | V0.36 |
|---|---|---|
| Fault 2 | bits 4–6 unnamed; bit 9 `Fan_DeviceFault`; the rest as V0.36 | bits 4–6 `AuxVolt Error`, `Grid Flashover`, `Ground fault`; bit 9 `Out_Fan_DeviceFault` |
| Fault 7 | `HmiEepromFault`, `SciCommsFault`, `Meter_Lost` | `HmiEepromFault`, `Meter1_Lost`, `SciCommsFault`, `Meter2_Lost`, `Meter3_Lost` |
| Fault 8 | `BMS_Fault_` `VOLT`, `TEPR`, `IN_COM`, `DCOV`, `RV`, `RELAY`, `CELL`, `OTHER` | `BMS AD_AFE Fault`, `BMS Tepr Fault`, `BMS InCom Fault`, `BMS_Other_Fault`, `BMS PreChg Fault`, `BMS Relay Fault`, `BMS Cell Fault`, `44`, `BMS Volt Fault`, `BMS OutCom Fault`, `BMS ISO Fault`, `BMS Check Fault` |
| Fault 9 | `BMS_Protect_` `PRE_CHG`, `CHG_OV`, `DSG_UV`, `CHG_OT`, `CHG_UT`, `DSG_OT`, `DSG_UT`, `DSG_OC`, `CHG_OC`, `OCD`, `DSG_USOC`, `OFFLINE`, `OVD`, `OTD`, `OSOP`, `NC_FAULT` | A.5.1 |
| Fault 10 | the same as Fault 9 with `BMS_Alarm_` | A.5.1 |

Fault 7 disagrees on bits 1 and 2; Faults 8–10 disagree on every bit. Nothing
on this unit has settled it: all sixteen words have read 0 in every session.
**The integration uses V0.36's names**: the newer source, written for this
model. A Meter 1 cable pulled out for a moment would show which bit of Fault 7
is Meter1_Lost (guess G14).

### 5.3 How the cloud uses them

- **Clock, 20001–20006** — measured: the cloud writes it once per connection,
  in its first poll, with fn 16, and reads it back; one write in the relay
  run's 12 polls, none at midnight. It writes the plant's local time (UTC+3
  for this unit). How it picks the time zone is guess G10.
- **11121 × 3, Meter 1's phase currents (V0.36)** — measured: the cloud's
  request always carries a bad CRC (`9D F4`, correct `5C 34`), so the cloud
  never reads 11121–11123. **This unit answers them** (measured 2026-12-15,
  `relay_client.py` through the BLE relay, right after `11000 × 114`):
  `009f 007a 0077`, 1.59 / 1.22 / 1.19 A, with Meter 1 power 108 / 27 / 0 W.
- **Identity 10000 × 32** — measured: read in the first poll of a connection
  only. The full list of reads is in `conversation4.raw`; PROTOCOL.md §7.2 has
  the first capture's.
- **Later polls on the same connection** — measured, every 5 minutes: no
  `AA 55` handshake but a single `0x15 / 0x0B` in the middle, no `10000 × 32`,
  no clock write; 47 reads. After the bad-CRC `11121 × 3` the cloud waits 10 s,
  then sends `11011 × 1` and `10618 × 2`, which close every poll. Between polls
  it sends the `0x15 / 0x02` keepalive, unanswered. The list of reads is the
  one of capture 3, byte for byte, 24 days later.
- **What the cloud never reads**, in the captures and the relay run: 10182,
  10186–10199, 12000–12008, 20117–20121, 20123–20124, 40000–41135. It never
  sends function `0x41` there.

### 5.4 Values of this unit without a battery

The baseline to compare with once the battery is in (section 9). Raw words from
`conversation4.raw`, night, inverter idle; all identical in captures 2 and 3
except where noted.

| Registers | Raw words |
|---|---|
| 10032–10175 BMS serials | all 0 |
| 10176–10181 versions | 121, 100, 203, 0, 0, 39 |
| 10183–10185 model type, BMS hardware and protocol versions | 0, 0, 0: N3-HV, no BMS |
| 10200–10215 self-test results | all 0 (the self-test has presumably never run) |
| 11020–11056 battery and BMS | 11020 = 6 (0.6 V), all the rest 0; generating (capture 3) 11020 = 120 (12.0 V), 11022 = −3 W |
| 11057 inverter state | 0 Wait at night; 2 Normal generating (capture 3) |
| 11058, 11059 connect states | BMS 0 (NG), Meter1 1 (OK) |
| 11114–11120 versions again, parallel mode, slave ID | 121, 100, 203, 0, 0, 0, 0: Single, slave ID 0 |
| 14003–14008 charge / discharge energy | all 0 |
| 20000–20013 | 1; clock; 0, 6, 1, 1, 1, 1, 0 |
| 20100–20116 | 0, 1, 0, 1, 1, 1, 0, 0, 0, 0, then hot standby 1, Meter 2 off, Meter 3 off, battery model 254 and 254, RCR off, Single |
| 20122 EPS mode | 1, on |
| 21000, 21016–21022 | 0; 300, 300, 5, 5, 0, 100, 0 |
| 22000–22008 | 7, 10, 6000, 10, 6000, 2530, 2070, 5010, 4990 |
| 22100–22110 | 5, 2645, 50, 2645, 50, 1840, 50, 1840, 50, 2530, 31 |
| 22200–22209 | 1, 5050, 50, 5050, 50, 4950, 50, 4950, 50, 15 |
| 23000–23010 | 0, 0, 10, 5020, 5, 5020, 4970, 5, 4980, 60, 1 |
| 23100–23109 | 0, 1950, 2150, 2530, 2580, 0, 0, 1, 100, 5 (P(u) tau 5 s) |
| 23200–23225 | 0, 100, 0, 2415, 2254, 100, 50, 90, 100, 0, 0, 0, 0, 1, 20, 5, 93, 440, 97, 0, 103, 0, 107, 440, 5, 40 (Q(U) tau 5 s, min cos phi 0.40) |
| 23300–23316 | 0, 0, 70, 270, 30, 130, 0, 30, 125, 150, 120, 150, 115, 150, 85, 110, 0 (zero current mode off) |
| 23400–23401 | 0, 5 |

Every value of a register V0.36 added fits its scope, but two: 254 in 20113 and
20114, No Battery, whose value the table does not print (5.1); and slave ID 0
in 11120 on a single inverter, where V0.36 says 0x55 means "not a slave".

The values of the registers no document lists are in section 6.

### 5.5 Energy: the meters' own counters

Neither document has a register with a meter's own import or export counter.
14009 and 14012 are the inverter's counts of the energy sent to and taken from
the grid (A.4.7, the Chinese names); the integration shows them as grid export
and grid import. A grid meter's display may differ from them: it may count
each phase on its own, where the inverter counts the sum of the phases. The
integration's per-phase estimates (DESIGN.md) are for that comparison.

## 6. Registers outside the documents, and V0.36's additions as read here

All measured on this unit; meanings are guesses where marked.

**The registers V1.00 lacks and V0.36 names:**

| Registers | The cloud reads | Value here | V0.36 says |
|---|---|---|---|
| 10183–10185 | 10183 × 3 | 0, 0, 0 | model type N3-HV; BMS hardware and protocol versions |
| 10186–10199 | — | never read | RSV |
| 11114–11118 | inside 11114 × 7 | 121, 100, 203, 0, 0 | the five versions of 10176–10180 again: **confirmed**, equal in every session |
| 11119–11120 | inside 11114 × 7 | 0, 0 | parallel mode Single; slave ID 0 (5.4) |
| 11121–11123 | 11121 × 3, bad CRC | answered to a correct request: 159, 122, 119 (5.3) | Meter 1 R/S/T current, A / 100 |
| 11124–11157 | 11124 × 34 | live | the 32-bit powers: **confirmed** (capture 3), table below |
| 12000–12008 | — | never read | system values |
| 20110–20116 | inside 20100 × 14; × 1 each from 20114 | 1, 0, 0, 254, 254, 0, 0 | hot standby, Meter 2 and 3, battery model set and shown, RCR, parallel master |
| 20117–20121 | — | never read | reserved for the export limit; peak shaving SOC |
| 20122 | × 1 | 1 | EPS mode |
| 20123–20124 | — | never read | main breaker current limit; meter model |
| 21022 | × 1 | 0 | test mode power command |
| 23109 | inside 23100 × 10 | 5 | P(u) tau, s |
| 23224–23225 | inside 23200 × 26 | 5, 40 | Q(U) tau, s; min cos phi, 0.40 |
| 23316 | inside 23300 × 17 | 0 | zero current mode |
| 50028 | × 1 | 0 | Meter 1 CT direction (the change log only) |

**Registers no document lists:**

| Registers | The cloud reads | Value here | What we know |
|---|---|---|---|
| 10500–10563 | 10500 × 64 | exception 02 | guess G6: the cloud probing for another device family |
| 10600–10617, 10618–10619 | 10600 × 18, 10618 × 2 | exception 02 | guess G6, same probe |
| 20125–20129 | 20125 × 5 | 0 × 5 | the change log's 20117~20129 include them; the table stops at 20124 |
| 20130 | × 1 | 4200 | guess G1: the page's "RCR EnWGl4a Limit Power[0,4200]" |
| 20131–20151 | 20131 × 21 | 0 × 21 | settings range (G5); candidates for section 7 |
| 23620–23626 | 23620 × 7 | not data | guess G7: a comms buffer, layout below |
| 23640–23646, 23660–23666 | × 7 each | exception 02 | — |
| 50029–50030 | × 1 each | 12, 0 | never changed in any session (G11) |
| 50031, 50032, 50035 | × 1 each | exception 02 | — |

**11124–11157, I32 copies of the power registers** (confirmed in capture 3,
PROTOCOL.md §7.6, and by V0.36): big-endian signed 32-bit, two registers per
field.

| I32 | Field | Capture 3 | I16 source | Capture 3 |
|---|---|---|---|---|
| 11124 | battery power | −3 | 11022 | −3 |
| 11126 / 11128 / 11130 / 11132 | Meter1 R / S / T / total | 437 / −189 / −243 / 4 | 11098–11101 | 436 / −191 / −243 / 1 |
| 11134–11140 | Meter2 R / S / T / total | 0 | 11102–11105 | 0 |
| 11142–11148 | Meter3 R / S / T / total | 0 | 11106–11109 | 0 |
| 11150 / 11152 / 11154 / 11156 | Load R / S / T / total | 741 / 38 / 41 / 820 | 11110–11113 | 740 / 37 / 42 / 819 |

They carry the sign without doubt and cannot clip at ±32767 W. V0.36's note
says they start with "N3HV ver2.01"; this unit's HMI firmware is 2.03.

**23620 × 7, the reply byte by byte** (measured; the reading is guess G7):

```
request   01 03 5C 44 00 07 56 4D                       23620 × 7
before    01 03 0A 00 00 00 00 00 00 00 00 00 00 24 B6  reply to 20125 × 5, sent just before
reply     01 03 0E 44 00 07 56 4D 00 00 00 00 00 24 B6 00 00 39 2B
buffer       0  1  2  3  4  5  6  7  8  9 10 11 12 13 14 15 16
```

Buffer bytes 3–7 are the request's own bytes, bytes 8–14 the tail of the
previous reply, its CRC `24 B6` included, bytes 15–16 zero.

## 7. Web page settings without a documented register

V0.36 names the registers of eight settings this section listed before
(Meter2 and Meter3 En/Dis, Battery model, RCR En/Dis, Parallel master, EPS
mode: 5.1). These are left. Values after Read on 2026-10-14. **The
"candidates" column is guessing only**: it lists the registers whose value fits
the page's value, nothing more.

| # | Page section, label | Control | Page value | Candidates (guess) |
|---|---|---|---|---|
| 1 | Basic, AFCI En/Dis | dropdown | Disabled | one of the zeros |
| 2 | Basic, AFCI_sensitivity[1,10] | number | 0, outside its own range | one of the zeros |
| 3 | Basic, AFCI self-test | dropdown | Not self-checked | one of the zeros |
| 4 | Basic, RCR EnWGl4a Limit Power[0,4200] | number | 4200 | **20130 = 4200** — G1 |
| 5 | Basic, Battery awake | dropdown + Save | Disabled | one of the zeros; 24003 is a command, and the Command section has its own button for it |
| 6 | Command, AFCI faulty reset | button | — | a command; reading cannot find it |
| 7 | Command, AFCI factorySet | button | — | a command; reading cannot find it |
| 8 | Advanced, Dry contact | dropdown | Disabled | one of the zeros |

"The zeros": 20125–20129, 20131–20151, 50030. Left over with nothing on the
page: 50029 = 12.

## 8. Guesses

Each is unproven. How to settle G1 and G4: the write test in demo mode. The
mock module (`tests/mocks/mock_hf_lpt270.py --tcp`) carries Renac's demo plant
identity; `cloud_relay.py` between it and the cloud blocks every write outside
the clock and logs its register and value. Press Save on one field of the demo
plant's page at a time; each logged write names the field's register. Not with
the real inverter.

| # | Guess | Evidence | How to settle |
|---|---|---|---|
| G1 | 20130 is "RCR EnWGl4a Limit Power[0,4200]", in W | the only register holding 4200; the page shows 4200 and its range ends at 4200 | demo write test |
| G2 | *settled*: "EPS mode" is 20122 | V0.36; the page shows Enable, 20122 = 1 | — |
| G3 | *settled*: "Battery model" is 20113 (set) and 20114 (shown); "Parallel master" is 20116 | V0.36 | — |
| G4 | the other page settings of section 7 are among the zeros | the page shows Disabled or 0 for all of them; nothing tells them apart | demo write test |
| G5 | 20125–20151 are read-write settings | they sit inside the settings range, V0.36's 20110–20124 are RW but 20114, and they never changed in 24 days | a write accepted by the inverter, or a value change made on the page |
| G6 | 10500 × 64, 10600 × 18 and 10618 × 2 are the cloud probing for another device family | 10500 and 10600 are the app's `Renac10` blocks (PROTOCOL.md §3, §7.2); 10618 follows 10600 × 18 directly; all three get exception 02 | — |
| G7 | 23620 × 7 shows a comms buffer, not registers: the inverter writes the reply header over the request in one buffer and fills no data | every byte of the reply is accounted for (section 6); the cloud always reads 20125 × 5 just before it, so the reply never changes | read 23620 × 7 after a different frame: the bytes should follow that frame |
| G8 | *settled*: 11114–11118 are the versions of 10176–10180 again | V0.36 names them so; equal in every session | — |
| G9 | Q(U) 23217 (Qu_Q1) and 23223 (Qu_Q4) = 440 use gain 10 (44.0 % of Pn), not the documents' 100 | 440 fits neither gain 100 (4.4) nor V1.00's scope (60–100); 44 % is the reactive share at PF 0.90 (sin(acos 0.90) = 0.436), and the CosphiP curve here goes down to PF 0.90 (23207 = 90, gain 100); V0.36 prints a stray `10` in the Qu_Q rows' quantity cell, which may be a misplaced gain | the page's reactive power settings, if it has them |
| G10 | the cloud takes the clock's time zone from the plant the inverter serial is registered to | it wrote UTC+3 for this unit, and UTC+8 behind the mock carrying Renac's demo plant identity (relay log, 2026-10-13 22:25) | — |
| G11 | 50029–50030 are settings like 50028, the Meter 1 CT direction | V0.36's change log puts a meter setting at 50028; PROTOCOL.md §7.6 called 50028–50030 a live window, but nothing has moved them in any session | a session with the battery, or generating with load |
| G12 | function `0x41` reads a day's history: the file name a date (`240925`, 2024-09-25), 289 records of 62 bytes, one every 5 minutes (288 a day, plus one) | the example and the record count in A.3; the format of a record is not given | a read of one record, **only by the user's decision**: a function nobody has sent to this inverter |
| G13 | *settled*: 254 in 20113 and 20114 is "No Battery" | every capture is of this unit without a battery and reads 254 in both; the page shows No Battery; V0.31 added the option | — |
| G14 | V0.36's fault names are the right ones where the app's differ (5.2) | V0.36 is the newer document, for this model; the app serves several models | a fault: e.g. Meter 1's cable out for a moment should set Fault 7 bit 1 (V0.36's Meter1_Lost), not bit 2 (the app's Meter_Lost) |

## 9. With the battery: what to compare

When the battery module is installed: run the relay the same way
(`cloud_relay.py --live`, socket B pointed at it), build a new fixture the way
`conversation4.raw` was built (the first poll after the cloud connects plus the
requests later polls add, each with the reply the cloud got) and compare it
with `conversation4.raw` and section 5.4. Also read the "Para setting" tab
again.

Expected to change (guesses):

- 10032–10175: BMS serials, text instead of zeros; 10179–10180 and
  11117–11118 BMS versions; 10184–10185 BMS hardware and protocol versions.
- 11020–11057: battery and BMS live values; 11058 BMS connect state 0 → 1;
  11124 battery power (I32).
- 14003–14008: charge and discharge energy.
- 20113 and 20114: the battery model, away from 254 (No Battery).
- Possibly 50028–50030 (G11), 21016–21019.
- Fault 8–10 bits, should the battery report one: their names test G14.

Anything else that changes is new information. Compare the cloud's list of
reads too: with a battery it may read more.
