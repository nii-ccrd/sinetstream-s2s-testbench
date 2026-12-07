# testbench S4S

取得時刻とDevice UUIDを保持して送信します。以下にProfileごとのMQTTトピックと固定入力を示します。

## testbench/camera-segment/v1

`s4s/v1/testbench/camera-segment/v1/a7449b5e-92ed-4d94-97b4-5e45b7be132a/cam1/event`

```json
[
  {
    "bt": 1796259600,
    "n": "meta/boot_id",
    "vs": "11e1ca32-cab9-4000-ba09-101030201015"
  },
  {
    "n": "meta/seq",
    "u": "count",
    "v": 0
  },
  {
    "n": "event/name",
    "vs": "segment_uploaded"
  },
  {
    "n": "media/id",
    "vs": "11e1ca32-cab9-4000-ba09-101030201015"
  },
  {
    "n": "media/duration",
    "u": "s",
    "v": 2
  },
  {
    "n": "segment/upload",
    "vs": "01e1ca32-cab9-4000-ba09-101030201015"
  },
  {
    "n": "segment/bytes",
    "u": "B",
    "v": 100000
  },
  {
    "n": "segment/frames",
    "u": "count",
    "v": 50
  },
  {
    "n": "segment/sha256",
    "vs": "abababababababababababababababababababababababababababababababab"
  },
  {
    "n": "segment/codec",
    "vs": "h264"
  },
  {
    "n": "segment/projection",
    "vs": "flat"
  },
  {
    "n": "segment/clock",
    "vs": "estimated"
  },
  {
    "n": "segment/uncertainty",
    "u": "s",
    "v": 0.02
  }
]
```

## testbench/tracker/v1

`s4s/v1/testbench/tracker/v1/b4d2e597-135a-4f24-8c9c-0e4a6d012345/test-01/periodic`

```json
[
  {
    "bt": 1796256001,
    "n": "meta/boot_id",
    "vs": "testbench-boot-01"
  },
  {
    "n": "meta/seq",
    "u": "count",
    "v": 1
  },
  {
    "n": "gps/fix",
    "v": 1
  },
  {
    "n": "gps/lat",
    "u": "lat",
    "v": 35
  },
  {
    "n": "gps/lon",
    "u": "lon",
    "v": 139
  },
  {
    "n": "imu/ax",
    "u": "m/s2",
    "v": 0.12
  },
  {
    "n": "imu/ay",
    "u": "m/s2",
    "v": -0.08
  },
  {
    "n": "imu/az",
    "u": "m/s2",
    "v": 9.79
  }
]
```

## testbench/tracker/v2

`s4s/v1/testbench/tracker/v2/b4d2e597-135a-4f24-8c9c-0e4a6d012345/test-01/periodic`

```json
[
  {
    "bt": 1796256002,
    "n": "meta/boot_id",
    "vs": "bench-50"
  },
  {
    "n": "meta/config_id",
    "vs": "bmi270-native-16g-2000dps-100hz"
  },
  {
    "n": "meta/seq",
    "u": "count",
    "v": 4
  },
  {
    "n": "gps/fix",
    "v": 1
  },
  {
    "n": "gps/lat",
    "u": "lat",
    "v": 35
  },
  {
    "n": "gps/lon",
    "u": "lon",
    "v": 139
  }
]
```

