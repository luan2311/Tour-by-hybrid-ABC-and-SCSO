import { Link } from "react-router-dom";
export default function TourCard({
  id,
  title,
  subtitle,
  price,
  imageUrl,
  altText,
  linkTo,
}) {
  const destination = linkTo || `/tour/${id}`;
  return (
    <div className="group flex flex-col gap-3 rounded-xl bg-white shadow-sm hover:shadow-xl transition-shadow duration-300 overflow-hidden border border-[#E5E7EB]">
      {" "}
      <div className="w-full bg-center bg-no-repeat aspect-[4/3] bg-cover overflow-hidden">
        {" "}
        <div
          className="w-full h-full bg-cover bg-center group-hover:scale-105 transition-transform duration-300"
          title={altText}
          style={{ backgroundImage: `url(${imageUrl})` }}
        ></div>{" "}
      </div>{" "}
      <div className="p-4 flex flex-col flex-grow">
        {" "}
        <h3 className="text-base font-bold flex-grow">{title}</h3>{" "}
        <p className="text-[#0056D2] text-sm mt-1 font-semibold">
          {subtitle} - {price}
        </p>{" "}
        <Link
          to={destination}
          className="mt-4 flex items-center justify-center rounded-lg h-10 px-4 bg-primary/10 text-primary text-sm font-bold hover:bg-primary/20 transition-colors"
        >
          {" "}
          Xem Chi Tiết{" "}
        </Link>{" "}
      </div>{" "}
    </div>
  );
}
