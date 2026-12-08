class Abacus < Formula
  desc "TUI/CLI cockpit for coding agents, tasks, leases, queues and board"
  homepage "https://github.com/andrew-bierman/abacus"
  license "GPL-3.0-or-later"

  on_macos do
    if Hardware::CPU.arm?
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.20.4/abacus_0.20.4_darwin_arm64.tar.gz"
      sha256 "166ee07a335f1a2fb18d95b68c2a6634f56b960ee0906e144148ba958ddb50bd"
    else
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.20.4/abacus_0.20.4_darwin_amd64.tar.gz"
      sha256 "562068f29fa24e1238836df4e5a3f152562977a9165a909588a67858e8fe59b1"
    end
  end

  on_linux do
    if Hardware::CPU.arm?
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.20.4/abacus_0.20.4_linux_arm64.tar.gz"
      sha256 "5a861fbdfea166aac29913a25604c7be5eb1ee741ef6c6468ea5b3728d7fa2b4"
    else
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.20.4/abacus_0.20.4_linux_amd64.tar.gz"
      sha256 "dfdc280548dd870fc8bfd596f55b538a6ef6079d9454e2a9292f96f5c6eef883"
    end
  end

  def install
    bin.install "abacus"
  end

  test do
    assert_match version.to_s, shell_output("#{bin}/abacus version")
  end
end
