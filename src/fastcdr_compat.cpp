// ros-jazzy-nav2-msgs 1.3.14 calls Cdr::serialize overloads that
// ros-jazzy-fastcdr 2.2.5 no longer exports. Forward them to the
// overloads that library still provides.

namespace eprosima::fastcdr {

class Cdr {
 public:
  Cdr& serialize(char value);
  Cdr& serialize(short value);
  Cdr& serialize(int value);
  Cdr& serialize(long value);
  Cdr& serialize(signed char value);
  Cdr& serialize(unsigned short value);
  Cdr& serialize(unsigned int value);
  Cdr& serialize(unsigned long value);
  Cdr& serialize(unsigned char const& value);
  Cdr& serialize(char* value);
};

Cdr& Cdr::serialize(signed char value) {
  return serialize(static_cast<char>(value));
}

Cdr& Cdr::serialize(unsigned short value) {
  return serialize(static_cast<short>(value));
}

Cdr& Cdr::serialize(unsigned int value) {
  return serialize(static_cast<int>(value));
}

Cdr& Cdr::serialize(unsigned long value) {
  return serialize(static_cast<long>(value));
}

Cdr& Cdr::serialize(unsigned char const& value) {
  return serialize(static_cast<char>(value));
}

Cdr& Cdr::serialize(char* value) {
  return serialize(*value);
}

}  // namespace eprosima::fastcdr