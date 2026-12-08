class Abacus < Formula
  desc "TUI/CLI cockpit for coding agents, tasks, leases, queues and board"
  homepage "https://github.com/andrew-bierman/abacus"
  license "GPL-3.0-or-later"

  on_macos do
    if Hardware::CPU.arm?
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.19.0/abacus_0.19.0_darwin_arm64.tar.gz"
      sha256 "a8816a2e50413bce072c25fe34a8791b466239aacd02ff670e432d371f2c0779"
    else
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.19.0/abacus_0.19.0_darwin_amd64.tar.gz"
      sha256 "9114942224797ee8d39afb562aba6f7643000cce579ffa2342c183816a2d3d19"
    end
  end

  on_linux do
    if Hardware::CPU.arm?
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.19.0/abacus_0.19.0_linux_arm64.tar.gz"
      sha256 "96e2b3a9ea8fa2b3fa02dd2e25e6b92023a6dd669a3102c302251490bc0febee"
    else
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.19.0/abacus_0.19.0_linux_amd64.tar.gz"
      sha256 "2f66b747848e9a0482775096e7170d9d7130bccc96c1d06f282f85ae7a76de6d"
    end
  end

  def install
    bin.install "abacus"
  end

  test do
    assert_match version.to_s, shell_output("#{bin}/abacus version")
  end
end
