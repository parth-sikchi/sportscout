"""Refresh every sport. One failing source doesn't stop the others."""

try:
    from updaters import _bootstrap  # noqa: F401
except ImportError:
    import _bootstrap  # noqa: F401

from updaters import update_cricket, update_f1, update_football

UPDATERS = [update_f1, update_football, update_cricket]


def main():
    failed = []
    for updater in UPDATERS:
        print(f"Updating {updater.SPORT}...")
        try:
            events = updater.update()
        except Exception as e:  # keep going; report at the end
            print(f"  Failed: {e}")
            failed.append(updater.SPORT)
            continue
        print(f"  Saved {len(events)} events.")

    if failed:
        print(f"\nDone with failures: {', '.join(failed)} kept their old data.")
    else:
        print("\nAll sports updated successfully.")


if __name__ == "__main__":
    main()
