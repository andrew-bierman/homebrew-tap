class Abacus < Formula
  desc "TUI/CLI cockpit for coding agents, tasks, leases, queues and board"
  homepage "https://github.com/andrew-bierman/abacus"
  license "GPL-3.0-or-later"

  on_macos do
    if Hardware::CPU.arm?
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.22.4/abacus_0.22.4_darwin_arm64.tar.gz"
      sha256 "bad4311850b9a9e2844187d541c5401b9bebb15eff1c06a39e520400bdee2d28"
    else
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.22.4/abacus_0.22.4_darwin_amd64.tar.gz"
      sha256 "5ebb5c3d5b05cdf2cceca328aaaba9d60482b932017539c179e2b258b2e7890b"
    end
  end

  on_linux do
    if Hardware::CPU.arm?
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.22.4/abacus_0.22.4_linux_arm64.tar.gz"
      sha256 "1be6884f2fcf9dcd2f7a55fd2d0bc75da2e7bebd2f70cb59dce4fca91712f1fb"
    else
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.22.4/abacus_0.22.4_linux_amd64.tar.gz"
      sha256 "a44dd5b1d8c2186590b19cce910ea35256874ca791c2e099b981ba9666c3bf94"
    end
  end

  def install
    bin.install "abacus"
  end

  test do
    assert_match version.to_s, shell_output("#{bin}/abacus version")
  end
end
