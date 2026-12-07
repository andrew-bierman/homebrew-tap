class Abacus < Formula
  desc "TUI/CLI cockpit for coding agents, tasks, leases, queues and board"
  homepage "https://github.com/andrew-bierman/abacus"
  license "GPL-3.0-or-later"

  on_macos do
    if Hardware::CPU.arm?
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.16.0/abacus_0.16.0_darwin_arm64.tar.gz"
      sha256 "dc046585edc7833c6150fd188e3abc87e8ac18d737916cd3acb751134eab2c4b"
    else
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.16.0/abacus_0.16.0_darwin_amd64.tar.gz"
      sha256 "fcbc2f2a13a6a880222fc56c03b14e22bd3ab0440a282b2c01698e423c40753a"
    end
  end

  on_linux do
    if Hardware::CPU.arm?
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.16.0/abacus_0.16.0_linux_arm64.tar.gz"
      sha256 "4615c7fc35758003d40aa116995918ad8f4aeb6bf8a20d55fe1d14fbb94e9832"
    else
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.16.0/abacus_0.16.0_linux_amd64.tar.gz"
      sha256 "64cf4bbd095b06b60ef1fa6323c970e667ace3321bd0188e77569d931078b40f"
    end
  end

  def install
    bin.install "abacus"
  end

  test do
    assert_match version.to_s, shell_output("#{bin}/abacus version")
  end
end
