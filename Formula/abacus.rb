class Abacus < Formula
  desc "TUI/CLI cockpit for coding agents, tasks, leases, queues and board"
  homepage "https://github.com/andrew-bierman/abacus"
  license "GPL-3.0-or-later"

  on_macos do
    if Hardware::CPU.arm?
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.14.0/abacus_0.14.0_darwin_arm64.tar.gz"
      sha256 "40e82ccdcb4f5647855477b766f2fb2038837553f9af8c77c5523e509f2c76bd"
    else
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.14.0/abacus_0.14.0_darwin_amd64.tar.gz"
      sha256 "2a3cadc5ef49d3cfb9fe731e96dcaa43dcaead60b34ad9eb5e5112f82e9106cf"
    end
  end

  on_linux do
    if Hardware::CPU.arm?
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.14.0/abacus_0.14.0_linux_arm64.tar.gz"
      sha256 "e68c3b62570e5eb9256ae121adbb26a1c20402e14a135bb98f10ec4fe02a9628"
    else
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.14.0/abacus_0.14.0_linux_amd64.tar.gz"
      sha256 "83353a503dcc5f559c1baaaf26ac2a5ea042b60779a7010a9aa75f108afd8689"
    end
  end

  def install
    bin.install "abacus"
  end

  test do
    assert_match version.to_s, shell_output("#{bin}/abacus version")
  end
end
