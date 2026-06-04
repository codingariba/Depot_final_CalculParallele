import time

class Dashboard:
    def __init__(self, consumer_a, consumer_b):
        self.ca = consumer_a
        self.cb = consumer_b

    def render(self):
        print("\n" + "=" * 60)
        print("                 LIVE DASHBOARD")
        print("=" * 60)

        print("\n Consumer A - By City:")
        if self.ca.stats:
            for city, count in self.ca.stats.items():
                print(f"   {city}: {count}")
        else:
            print("   No data yet")

        
        print("\n Consumer B - By Courier:")
        if self.cb.stats:
            for courier, count in self.cb.stats.items():
                print(f"   {courier}: {count}")
        else:
            print("   No data yet")

        total_a = sum(self.ca.stats.values()) if self.ca.stats else 0
        total_b = sum(self.cb.stats.values()) if self.cb.stats else 0

        print("\n TOTALS:")
        print(f"   Consumer A events: {total_a}")
        print(f"   Consumer B events: {total_b}")

        print("=" * 60)


    def run(self, interval=2):
        """
        Live dashboard loop (non-blocking friendly)
        """
        while True:
            self.render()
            time.sleep(interval)