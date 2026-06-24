import subprocess

def get_sysctl(name):
    try:
        output = subprocess.check_output(['sysctl', '-n', name])
        return int(output.strip())
    except Exception as e:
        print(f"Error getting sysctl {name}: {e}")
        return None

def main():
    pagesize = get_sysctl('hw.pagesize')
    physmem = get_sysctl('hw.physmem')

    active_count = get_sysctl('vm.stats.vm.v_active_count')
    inactive_count = get_sysctl('vm.stats.vm.v_inactive_count')
    cache_count = get_sysctl('vm.stats.vm.v_cache_count')
    laundry_count = get_sysctl('vm.stats.vm.v_laundry_count')
    wire_count = get_sysctl('vm.stats.vm.v_wire_count')
    free_count = get_sysctl('vm.stats.vm.v_free_count')

    arc_memory_all_bytes = get_sysctl('kstat.zfs.misc.arcstats.memory_all_bytes')
    arc_memory_free_bytes = get_sysctl('kstat.zfs.misc.arcstats.memory_free_bytes')
    arc_size_mb = get_sysctl('kstat.zfs.misc.arcstats.size')

    ## HEURISTICS

    print("### original fastfetch heuristic")
    print("-----------------------------------------------------------------\n")
    print("\tfree memory = free_pages + inactive_pages + cache_pages)")
    print("\tused memory = total - free memory)\n")

    if pagesize is None or physmem is None or active_count is None or inactive_count is None or cache_count is None or wire_count is None or free_count is None:
        print("Could not retrieve memory statistics.")
        return

    # hw.physmem is in bytes
    total_gib = physmem / (1024**3)
    
    # vm.stats.vm.v_free_count is in pages
    pages_free = free_count + inactive_count + cache_count
    free_bytes = pages_free * pagesize
    used_bytes = physmem - free_bytes;
    free_gib = free_bytes / (1024**3)
    used_gib = used_bytes / (1024**3)

    print(f"Total Memory: {total_gib:.2f} GiB")
    print(f"Free Memory:  {free_gib:.2f} GiB")
    print(f"Used Memory:  {used_gib:.2f} GiB")

    print("\n\n### original btop heuristic")
    print("-----------------------------------------------------------------\n")
    print("\tavailable memory = total memory - active - wire")
    print("\tfree memory = free pages")
    print("\tused memory = active pages + wired pages\n")

    active_bytes = active_count * pagesize
    wire_bytes = wire_count * pagesize
    available_bytes = physmem - active_bytes - wire_bytes
    free_bytes = free_count * pagesize
    used_bytes = wire_bytes + active_bytes

    free_gib = free_bytes / (1024**3)
    available_gib = available_bytes / (1024**3)
    used_gib = used_bytes / (1024**3)

    print(f"Total Memory: {total_gib:.2f} GiB")
    print(f"Available Memory: {available_gib:.2f} GiB")
    print(f"Free Memory: {free_gib:.2f} GiB")
    print(f"Used Memory: {used_gib:.2f} GiB")

    print("\n\n### original htop heuristic")
    print("-----------------------------------------------------------------\n")
    print("\tused memory = wired + active + laundry\n")

    active_bytes = active_count * pagesize
    wire_bytes = wire_count * pagesize
    laundry_bytes = laundry_count * pagesize

    used_gib = (active_bytes + wire_bytes + laundry_bytes) / (1024 ** 3)

    print(f"Total Memory: {total_gib:.2f} GiB")
    print(f"Used Memory: {used_gib:.2f} GiB")

    print("\n\n### arc data")
    print("-----------------------------------------------------------------\n")

    print(f"Arc Memory all: {(arc_memory_all_bytes / (1024**3)):.2f} GiB")
    print(f"Arc Memory free: {(arc_memory_free_bytes / (1024**3)):.2f} GiB")
    print(f"Arc size: {(arc_size_mb / (1024**3)):.2f} GiB")


if __name__ == "__main__":
    main()
