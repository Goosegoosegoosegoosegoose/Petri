-- idle.lua: runs nothing, so the grid's memory is free for uploading.
-- first("idle.lua"), replug, upload files, then first("petri.lua") and replug.
grid_led_all(0)
grid_led(1, 8, 4)
grid_refresh()
print("idle: nothing running, ready for uploads")
