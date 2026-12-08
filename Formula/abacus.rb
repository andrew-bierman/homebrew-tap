class Abacus < Formula
  desc "TUI/CLI cockpit for coding agents, tasks, leases, queues and board"
  homepage "https://github.com/andrew-bierman/abacus"
  license "GPL-3.0-or-later"

  on_macos do
    if Hardware::CPU.arm?
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.20.2/abacus_0.20.2_darwin_arm64.tar.gz"
      sha256 "6a8e65f24dfef841cbe33d68c64573943cba39b43ae20bc3ce7911a433fa97c8"
    else
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.20.2/abacus_0.20.2_darwin_amd64.tar.gz"
      sha256 "e58f434aee971a2044a00728a4271db6fcc61666b526cafba7f9afa945054376"
    end
  end

  on_linux do
    if Hardware::CPU.arm?
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.20.2/abacus_0.20.2_linux_arm64.tar.gz"
      sha256 "fde0e8cd5ddf82d55cac60523e856405011cda302e3be1040adc881294b8a984"
    else
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.20.2/abacus_0.20.2_linux_amd64.tar.gz"
      sha256 "9435d8f3824902ba82a5da0bab4e7ce361a455acf6a0087803c29d4eb038ca3f"
    end
  end

  def install
    bin.install "abacus"
  end

  test do
    assert_match version.to_s, shell_output("#{bin}/abacus version")
  end
end
