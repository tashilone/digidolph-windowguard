from windowguard import Window

quota = Window(2, 60)
for job in range(3):
    delay = quota.reserve()
    print(job, "defer" if delay else "admit")
